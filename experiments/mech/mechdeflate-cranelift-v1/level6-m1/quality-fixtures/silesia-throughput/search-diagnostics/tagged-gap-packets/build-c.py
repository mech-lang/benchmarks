"""Build exact relative-gap packet diagnostics with embedded fifth-byte tags."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copy2, copytree
from subprocess import run


PACKETS = r"""
#define HC_GAP_MASK 0x7fffU
#define HC_TAG_MASK UINT64_C(0x8000800080000000)

/*
 * The low halfword is the signed epoch position of the newest head.
 * Each other lane contains a gap from its newer neighbor and the
 * newer neighbor's tag. The fourth candidate has no tag in a packet.
 * A saved predecessor packet replaces its epoch position with the gap
 * to the node that owns it. Those links survive rebasing unchanged.
 */
static forceinline void
hc_gap_insert(struct hc_matchfinder *mf, u32 hash, u32 position,
              hc_bucket_t old, u32 tag)
{
	s32 delta = (s32)position - (mf_pos_t)old;
	u16 gap = delta < MATCHFINDER_WINDOW_SIZE ? (u16)delta : 0;
	hc_bucket_t saved = (old & ~UINT64_C(0xffff)) | gap;
	hc_bucket_write(&mf->next_tab[position], saved);
	u64 front = ((u64)(gap | tag) << 16) | position;
	hc_bucket_write(&mf->hash4_tab[hash], (old << 16 & UINT64_C(0xffffffff00000000)) | front);
}

static forceinline void
hc_gap_advance(const struct hc_matchfinder *mf, hc_bucket_t *packet,
               s32 *candidate, unsigned *lanes, s32 cutoff)
{
	if (--*lanes) {
		*packet >>= 16;
	} else {
		*packet = hc_bucket_read(&mf->next_tab[(u32)*candidate & (MATCHFINDER_WINDOW_SIZE - 1)]);
		*lanes = HC_BUCKET_WIDTH;
	}
	u32 gap = *packet & HC_GAP_MASK;
	*candidate = gap ? *candidate - (s32)gap : cutoff;
}

static forceinline void
hc_gap_rebase_heads(struct hc_bucket_slots *buckets)
{
#if defined(ARCH_ARM64)
	const int16x8_t change = { INT16_MIN, 0, 0, 0, INT16_MIN, 0, 0, 0 };
	for (u32 i = 0; i < (1U << HC_MATCHFINDER_HASH4_ORDER); i += 2) {
		int16x8_t lanes;
		memcpy(&lanes, &buckets[i], sizeof(lanes));
		lanes = vqaddq_s16(lanes, change);
		memcpy(&buckets[i], &lanes, sizeof(lanes));
	}
#else
	for (u32 i = 0; i < (1U << HC_MATCHFINDER_HASH4_ORDER); i++) {
		hc_bucket_t packet = hc_bucket_read(&buckets[i]);
		mf_pos_t anchor = (mf_pos_t)packet;
		u16 rebased = anchor >= 0 ? (u16)(anchor - MATCHFINDER_WINDOW_SIZE) : (u16)MATCHFINDER_INITVAL;
		hc_bucket_write(&buckets[i], (packet & ~UINT64_C(0xffff)) | rebased);
	}
#endif
}

#if HC_GAP_COUNTS
#include <stdio.h>
static u64 gap_visits, gap_tag_unknown, gap_tag_rejects, gap_group_rejects;

__attribute__((destructor)) static void
hc_gap_summary(void)
{
	fprintf(stderr, "tagged-gap-packets %llu %llu %llu %llu\n",
	        (unsigned long long)gap_visits, (unsigned long long)gap_tag_unknown,
	        (unsigned long long)gap_tag_rejects, (unsigned long long)gap_group_rejects);
}
#endif
"""


SEARCH = r"""
	unsigned lanes_left = HC_BUCKET_WIDTH;
	u32 remaining = max_search_depth;
	s32 candidate = (mf_pos_t)bucket;
	u64 tag_bits = (tag != 0) ? HC_TAG_MASK : 0;

	if (best_len < 4) {
		if (cur_node3 <= cutoff)
			goto out;

		seq4 = load_u32_unaligned(in_next);
		if (best_len < 3) {
			matchptr = &in_base[cur_node3];
			if (load_u24_unaligned(matchptr) == loaded_u32_to_u24(seq4)) {
				best_len = 3;
				best_matchptr = matchptr;
			}
		}

		do {
			if (candidate <= cutoff)
				goto out;

			matchptr = &in_base[candidate];
			bool matches = load_u32_unaligned(matchptr) == seq4;
			--remaining;
			if (matches) {
				best_matchptr = matchptr;
				best_len = lz_extend(in_next, matchptr, 4, max_len);
				if (!remaining || best_len >= nice_len)
					goto out;
			}
			hc_gap_advance(mf, &bucket, &candidate, &lanes_left, cutoff);
			if (matches)
				break;
		} while (remaining);
	}

	if (!remaining || best_len >= nice_len)
		goto out;

	seq4 = load_u32_unaligned(in_next);
	u32 tail_offset = best_len - 3;
	u32 tail = load_u32_unaligned(in_next + tail_offset);

	while (remaining && candidate > cutoff) {
#if HC_GAP_GROUPS
		if (lanes_left == 4 && remaining >= 3 &&
		    ((bucket ^ tag_bits) & HC_TAG_MASK) == HC_TAG_MASK) {
			u32 a = (bucket >> 16) & HC_GAP_MASK;
			u32 b = (bucket >> 32) & HC_GAP_MASK;
			u32 c = (bucket >> 48) & HC_GAP_MASK;
			if (!a || !b || !c)
				break;
			candidate -= (s32)(a + b + c);
			remaining -= 3;
			bucket >>= 48;
			lanes_left = 1;
			continue;
		}
#endif
		matchptr = &in_base[candidate];
		bool eligible = lanes_left == 1 || ((bucket ^ tag_bits) & UINT64_C(0x80000000)) == 0;
#if HC_GAP_COUNTS
		gap_visits++;
		gap_tag_unknown += lanes_left == 1;
		gap_tag_rejects += !eligible;
		gap_group_rejects += lanes_left == 4 && remaining >= 3 &&
			((bucket ^ tag_bits) & HC_TAG_MASK) == HC_TAG_MASK;
		if (!eligible && (matchptr[4] & 1) == (in_next[4] & 1))
			__builtin_trap();
#endif
		if ((!HC_GAP_FILTER || eligible) &&
		    load_u32_unaligned(matchptr + tail_offset) == tail &&
		    load_u32_unaligned(matchptr) == seq4) {
			len = lz_extend(in_next, matchptr, 4, max_len);
			if (len > best_len) {
				best_len = len;
				best_matchptr = matchptr;
				if (best_len >= nice_len)
					goto out;
				tail_offset = len - 3;
				tail = load_u32_unaligned(in_next + tail_offset);
			}
		}
		--remaining;
		hc_gap_advance(mf, &bucket, &candidate, &lanes_left, cutoff);
	}
"""


def transform(source, once):
    source = once(source, "/* Prepare the matchfinder for a new input buffer.  */",
                  PACKETS + "\n/* Prepare the matchfinder for a new input buffer.  */")
    source = once(source, "\tmatchfinder_rebase((mf_pos_t *)mf, sizeof(*mf));",
                  "\tmatchfinder_rebase(mf->hash3_tab, sizeof(mf->hash3_tab));\n"
                  "\thc_gap_rebase_heads(mf->hash4_tab);")
    source = once(source,
        "\thc_bucket_write(&mf->hash4_tab[hash4], hc_bucket_insert(bucket, cur_pos));\n"
        "\thc_bucket_write(&mf->next_tab[cur_pos], bucket);",
        "\tu32 tag = (in_next[4] & 1U) << 15;\n\thc_gap_insert(mf, hash4, cur_pos, bucket, tag);")
    source = once(source,
        "\t\thc_bucket_write(&mf->next_tab[cur_pos], bucket);\n"
        "\t\thc_bucket_write(&mf->hash4_tab[hash4], hc_bucket_insert(bucket, cur_pos));",
        "\t\tu32 tag = (in_next[4] & 1U) << 15;\n\t\thc_gap_insert(mf, hash4, cur_pos, bucket, tag);")
    first = source.index("\tunsigned lanes_left = HC_BUCKET_WIDTH;")
    last = source.index("\nout:\n\t*offset_ret", first)
    return source[:first] + SEARCH + source[last:]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("gap", "tag", "group", "census"))
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    output = stage / args.mode
    output.mkdir(exist_ok=True)
    base = root / "reference-four-exact"
    reference = lab.parent / "level6-evidence/libdeflate-reference"
    allocator_root = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = allocator_root / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    once = run_path(str(root / "shared-history-packets/build.py"))["replace_once"]
    copytree(base / "lib", output / "lib", dirs_exist_ok=True)
    for name in ("common_defs.h", "libdeflate.h", "deploy.h"):
        copy2(base / name, output / name)
    header = output / "lib/hc_matchfinder.h"
    header.write_text(transform(header.read_text(), once))
    cc = ["/usr/bin/clang", "-arch", "arm64", "-O2", "-DNDEBUG", "-std=gnu11",
          "-mmacosx-version-min=15.0", "-I", output,
          f"-DHC_GAP_FILTER={int(args.mode in ('tag', 'group'))}",
          f"-DHC_GAP_GROUPS={int(args.mode == 'group')}",
          f"-DHC_GAP_COUNTS={int(args.mode == 'census')}"]
    run([*cc, "-c", output / "lib/deflate_compress.c", "-o", output / "encoder.o"], check=True)
    run([*cc, "-Wl,-dead_strip", lab / "fixture-host.o", output / "encoder.o", base / "driver.o",
         reference / "libdeflate-alloc.o", reference / "libdeflate-arm.o", allocator,
         "-o", output / "worker"], check=True)


if __name__ == "__main__":
    main()
