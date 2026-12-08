"""Build shallow search diagnostics with stronger short or shared long lookup."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copyfile, copytree
from subprocess import run


SHIFTED = r"""
/* A later anchor can identify an older match at the same distance. */
static forceinline void
hc_direct_anchor(const struct hc_matchfinder *mf, const u8 *input,
		 const u8 *base, mf_pos_t cutoff, u32 seq4, u32 maximum,
		 u32 hash, u32 shift, u32 *best_len, const u8 **best_match)
{
	s32 candidate = (s32)mf->hash4_tab[hash] - (s32)shift;

	if (candidate > cutoff && (mf->previous_epoch || candidate >= 0) &&
	    &base[candidate] != *best_match)
		hc_direct_probe(input, &base[candidate], seq4, maximum,
				best_len, best_match);
}

"""

ANCHOR_CALLS = r"""
	u32 shift = best_len >= 4 ? best_len - 3 : 1;
	u32 hash = shift == 1 ? next_hashes[1] :
		lz_hash(get_unaligned_le32(in_next + shift), HC_MATCHFINDER_HASH4_ORDER);
	hc_direct_anchor(mf, in_next, in_base, cutoff, seq4,
			 max_len, hash, shift, &best_len, &best_matchptr);

	if (best_len < nice_len && max_len >= 8 && shift != 4) {
		hash = lz_hash(get_unaligned_le32(in_next + 4), HC_MATCHFINDER_HASH4_ORDER);
		hc_direct_anchor(mf, in_next, in_base, cutoff, seq4,
				 max_len, hash, 4, &best_len, &best_matchptr);
	}

"""


def paired_short(header, once):
    header = once(header, 'mf_pos_t hash3_tab[1UL << HC_MATCHFINDER_HASH3_ORDER];',
                  'u32 hash3_tab[1UL << HC_MATCHFINDER_HASH3_ORDER];')
    header = once(header, '(1UL << HC_MATCHFINDER_HASH3_ORDER) +\t\t\\\n'
                  '\t  (1UL << HC_MATCHFINDER_HASH4_ORDER)',
                  '(2UL << HC_MATCHFINDER_HASH3_ORDER) +\t\t\\\n'
                  '\t  (1UL << HC_MATCHFINDER_HASH4_ORDER)')
    header = once(header, '\tcur_node3 = mf->hash3_tab[hash3];',
                  '\tu32 short_nodes = mf->hash3_tab[hash3];\n'
                  '\tcur_node3 = (mf_pos_t)short_nodes;')
    previous = 'mf->hash3_tab[hash3] = cur_pos;'
    assert header.count(previous) == 2
    header = header.replace(previous,
        'mf->hash3_tab[hash3] = (mf->hash3_tab[hash3] << 16) | (u16)cur_pos;')
    first = '''
		if (load_u24_unaligned(matchptr) == loaded_u32_to_u24(seq4)) {
			best_len = 3;
			best_matchptr = matchptr;
		}
'''
    second = '''
		} else {
			mf_pos_t older = (mf_pos_t)(short_nodes >> 16);
			if (older > cutoff &&
			    load_u24_unaligned(&in_base[older]) == loaded_u32_to_u24(seq4)) {
				best_len = 3;
				best_matchptr = &in_base[older];
			}
		}
'''
    return once(header, first, first.removesuffix('\t\t}\n') + second.lstrip('\n'))


def shifted_long(header, once, visits):
    header = once(header, '#define DIRECT_PREFIX_VISITS 4', f'#define DIRECT_PREFIX_VISITS {visits}')
    header = once(header, 'mf_pos_t direct5[1UL << DIRECT_PREFIX_ORDER];\n'
                  '\tmf_pos_t direct8[1UL << DIRECT_PREFIX_ORDER];',
                  'bool previous_epoch;')
    start = header.index('static forceinline void\nhc_direct_hashes')
    stop = header.index('/* Every table hit', start)
    header = header[:start] + header[stop:]
    marker = '/* Prepare the matchfinder for a new input buffer.  */'
    header = once(header, marker, SHIFTED + marker)
    header = once(header, '\tmatchfinder_init(mf->direct5, sizeof(mf->direct5));\n'
                  '\tmatchfinder_init(mf->direct8, sizeof(mf->direct8));',
                  '\tmf->previous_epoch = false;')
    old_rebase = ('\tSTATIC_ASSERT(sizeof(*mf) % MATCHFINDER_SIZE_ALIGNMENT == 0);\n\n'
                  '\tmatchfinder_rebase((mf_pos_t *)mf, sizeof(*mf));')
    header = once(header, old_rebase,
        '\tsize_t bytes = offsetof(struct hc_matchfinder, previous_epoch);\n'
        '\tSTATIC_ASSERT(offsetof(struct hc_matchfinder, previous_epoch) %\n'
        '\t\t      MATCHFINDER_SIZE_ALIGNMENT == 0);\n'
        '\tmatchfinder_rebase((mf_pos_t *)mf, bytes);\n'
        '\tmf->previous_epoch = true;')
    start = header.index('\tmf_pos_t direct5 = cutoff, direct8 = cutoff;')
    stop = header.index('\t/* Compute the next hash codes.', start)
    header = header[:start] + header[stop:]
    start = header.index('\tif (direct8 > direct5) {')
    stop = header.index('\nout:', start)
    header = header[:start] + ANCHOR_CALLS + header[stop:]
    start = header.index('\t\tif ((cur_pos & (DIRECT_SKIP_STRIDE - 1)) == 0 &&')
    stop = header.index('\t\tnext_hashseq = get_unaligned_le32(++in_next);', start)
    return header[:start] + header[stop:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('wide3', 'paired3', 'anchors', 'anchors-one'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / args.mode
    out.mkdir()
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    baseline = root / 'prefix-length-edges/coalesce-absorb'
    packed = root / 'reference-four-exact'
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    copytree(baseline / 'lib', out / 'lib')
    for file in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(baseline / file, out / file)
    path = out / 'lib/hc_matchfinder.h'
    text = path.read_text()
    once = run_path(str(stage / 'build.py'))['replace_once']
    if args.mode == 'wide3':
        text = once(text, '#define HC_MATCHFINDER_HASH3_ORDER\t15',
                    '#define HC_MATCHFINDER_HASH3_ORDER\t17')
    elif args.mode == 'paired3':
        text = paired_short(text, once)
    else:
        text = shifted_long(text, once, 1 if args.mode.endswith('-one') else 4)
    path.write_text(text)
    cc = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
          '-mmacosx-version-min=15.0', '-I', out]
    run([*cc, '-c', out / 'lib/deflate_compress.c', '-o', out / 'encoder.o'], check=True)
    run([*cc, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', packed / 'driver.o',
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
