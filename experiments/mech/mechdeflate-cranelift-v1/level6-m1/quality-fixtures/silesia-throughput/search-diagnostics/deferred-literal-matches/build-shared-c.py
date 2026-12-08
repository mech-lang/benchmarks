"""Replace the independent five-byte dictionary with a tagged alternate."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copyfile, copytree
from subprocess import run


SHARED = r"""
/*
 * Each 32-bit lane has a position biased by 32768 and a two-byte tag.
 * The alternate holds the newest position with a tag different from
 * the current bucket head.
 */
static forceinline s32
hc_shared_position(u32 lane)
{
	return (s32)(u16)lane - 32768;
}

static forceinline u64
hc_shared_insert(u64 old, u32 position, u16 tag)
{
	u64 recent = (u32)old;
	u64 alternate = (u16)(recent >> 16) == tag ? old & UINT64_C(0xFFFFFFFF00000000) : recent << 32;
	u64 entry = ((u32)tag << 16) | (position + 32768);
	return alternate | entry;
}

#if HC_SHARED_EIGHT
static forceinline u32
hc_shared_eight_hash(const u8 *input)
{
	u64 prefix = get_unaligned_le64(input);
	return lz_hash((u32)prefix ^ ((u32)(prefix >> 32) * 0xc2b2ae35U),
		       DIRECT_PREFIX_ORDER);
}
#endif

"""


INITIALIZE = r"""/* Prepare the matchfinder for a new input buffer. */
static forceinline void
hc_matchfinder_init(struct hc_matchfinder *mf)
{
	matchfinder_init((mf_pos_t *)mf->hash3_tab, sizeof(mf->hash3_tab));
	memset(mf->hash4_tab, 0, sizeof(mf->hash4_tab));
#if HC_SHARED_EIGHT
	matchfinder_init(mf->direct8, sizeof(mf->direct8));
#endif
}

static forceinline void
hc_matchfinder_slide_window(struct hc_matchfinder *mf)
{
	matchfinder_rebase((mf_pos_t *)mf->hash3_tab, sizeof(mf->hash3_tab));
	const uint16x8_t cut = vreinterpretq_u16_u32(vdupq_n_u32(32768));
	for (u32 i = 0; i < (1UL << HC_MATCHFINDER_HASH4_ORDER); i += 2) {
		uint16x8_t lanes;
		memcpy(&lanes, &mf->hash4_tab[i], sizeof(lanes));
		lanes = vqsubq_u16(lanes, cut);
		memcpy(&mf->hash4_tab[i], &lanes, sizeof(lanes));
	}
#if DIRECT_PREFIX_VISITS > 1
	matchfinder_rebase(mf->next_tab, sizeof(mf->next_tab));
#endif
#if HC_SHARED_EIGHT
	matchfinder_rebase(mf->direct8, sizeof(mf->direct8));
#endif
}

"""


ADD_CURRENT = r"""
	/* Read the next key once to update the head tag and advance the hashes. */
	next_hashseq = get_unaligned_le32(in_next + 1);
	u16 tag = next_hashseq >> 16;
	mf->hash4_tab[hash4] = hc_shared_insert(saved_heads, cur_pos, tag);
#if DIRECT_PREFIX_VISITS > 1
	mf->next_tab[cur_pos] = cur_node4;
#endif

	u32 alternate = saved_heads >> 32;
	s32 direct5 = (u16)(alternate >> 16) == tag ?
		      hc_shared_position(alternate) : cutoff;
#if HC_SHARED_EIGHT
	mf_pos_t direct8 = cutoff;
	if (max_len >= 8) {
		u32 hash8 = hc_shared_eight_hash(in_next);
		direct8 = mf->direct8[hash8];
		mf->direct8[hash8] = cur_pos;
	}
#endif

	/* Compute the next hash codes. */
"""

DIRECT_CHECK = r"""
#if HC_SHARED_EIGHT
	if (direct8 > direct5) {
		mf_pos_t newer = direct8;
		direct8 = direct5;
		direct5 = newer;
	}
#endif
	if (direct5 > cutoff && &in_base[direct5] != best_matchptr) {
		hc_direct_probe(in_next, &in_base[direct5], seq4, max_len,
				&best_len, &best_matchptr);
		if (best_len >= nice_len)
			goto out;
	}
#if HC_SHARED_EIGHT
	if (direct8 > cutoff && direct8 != direct5 &&
	    &in_base[direct8] != best_matchptr)
		hc_direct_probe(in_next, &in_base[direct8], seq4, max_len,
				&best_len, &best_matchptr);
#endif
"""

SKIP_UPDATE = r"""
		u64 saved_heads = mf->hash4_tab[hash4];
#if DIRECT_PREFIX_VISITS > 1
		mf->next_tab[cur_pos] = hc_shared_position((u32)saved_heads);
#endif
#if HC_SHARED_EIGHT
		if ((cur_pos & (DIRECT_SKIP_STRIDE - 1)) == 0 &&
		    in_end - in_next >= 8)
			mf->direct8[hc_shared_eight_hash(in_next)] = cur_pos;
#endif
		next_hashseq = get_unaligned_le32(++in_next);
		mf->hash4_tab[hash4] = hc_shared_insert(saved_heads, cur_pos, next_hashseq >> 16);
"""


def transform(text, visits, once):
    text = once(text, '#include "matchfinder_common.h"', '#include "matchfinder_common.h"\n#include <arm_neon.h>')
    text = once(text, '#define DIRECT_PREFIX_VISITS 4', f'#define DIRECT_PREFIX_VISITS {visits}')
    text = once(text, 'mf_pos_t hash4_tab[1UL << HC_MATCHFINDER_HASH4_ORDER];',
                'u64 hash4_tab[1UL << HC_MATCHFINDER_HASH4_ORDER];')
    text = once(text, '\tmf_pos_t direct5[1UL << DIRECT_PREFIX_ORDER];\n\tmf_pos_t direct8[1UL << DIRECT_PREFIX_ORDER];',
                '#if HC_SHARED_EIGHT\n\tmf_pos_t direct8[1UL << DIRECT_PREFIX_ORDER];\n#endif')
    start = text.index('static forceinline void\nhc_direct_hashes(')
    end = text.index('/* Every table hit', start)
    text = text[:start] + SHARED + text[end:]
    start = text.index('/* Prepare the matchfinder for a new input buffer.')
    end = text.index('/*\n * Find the longest match', start)
    text = text[:start] + INITIALIZE + text[end:]
    text = once(text, '\tcur_node4 = mf->hash4_tab[hash4];',
                '\tu64 saved_heads = mf->hash4_tab[hash4];\n'
                '\tcur_node4 = hc_shared_position((u32)saved_heads);')
    start = text.index('\t/* Update for length 4 matches.')
    end = text.index('\tnext_hashes[0] = lz_hash(next_hashseq', start)
    text = text[:start] + ADD_CURRENT + text[end:]
    start = text.index('\tif (direct8 > direct5) {')
    end = text.index('out:\n', start)
    text = text[:start] + DIRECT_CHECK + text[end:]

    start = text.index('#if DIRECT_PREFIX_VISITS > 1\n\t\tmf->next_tab[cur_pos] = mf->hash4_tab[hash4];')
    end = text.index('\t\thash3 = lz_hash(next_hashseq', start)
    text = text[:start] + SKIP_UPDATE + text[end:]
    return text


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('shared-four', 'shared-two', 'shared-only'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / args.mode
    out.mkdir()
    baseline = stage / 'recent'
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    packed = root / 'reference-four-exact'
    host = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = host / 'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    once = run_path(str(root / 'shared-history-packets/build.py'))['replace_once']
    copytree(baseline / 'lib', out / 'lib')
    for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(baseline / name, out / name)
    header = out / 'lib/hc_matchfinder.h'
    header.write_text(transform(header.read_text(), 2 if args.mode == 'shared-two' else 4, once))
    cc = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
          '-mmacosx-version-min=15.0', '-I', out, '-DHC_RECOVER_COUNT=0', '-DHC_RECOVER_MAX=8',
          '-DHC_RECOVER_MARGIN=3', f'-DHC_SHARED_EIGHT={int(args.mode != "shared-only")}']
    run([*cc, '-c', out / 'lib/deflate_compress.c', '-o', out / 'encoder.o'], check=True)
    run([*cc, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', packed / 'driver.o',
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
