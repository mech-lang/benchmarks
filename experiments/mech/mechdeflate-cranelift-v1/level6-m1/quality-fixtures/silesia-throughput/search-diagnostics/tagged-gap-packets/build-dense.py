"""Keep contiguous predecessor positions for busy Level 6 C hash buckets."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copy2, copytree
from subprocess import run


TYPES = r"""
#define HC_DENSE_RING 64
#define HC_DENSE_SIZE (1U << HC_DENSE_ORDER)

struct hc_dense_bucket {
	u64 newest;
	u16 owner;
	u8 count;
	u8 cursor;
	u32 positions[HC_DENSE_RING];
};

struct hc_dense_view {
	const u32 *positions;
	unsigned count;
	unsigned cursor;
};

"""


FIELDS = r"""

	u64 dense_epoch;
	struct hc_dense_bucket dense[HC_DENSE_SIZE];
"""


RECORD = r"""
#if HC_DENSE_COUNTS
#include <stdio.h>
static u64 dense_updates, dense_admissions, dense_visits, ordinary_visits;

__attribute__((destructor)) static void
hc_dense_totals(void)
{
	fprintf(stderr, "dense-position-rings %llu %llu %llu %llu\n",
	        (unsigned long long)dense_updates, (unsigned long long)dense_admissions,
	        (unsigned long long)dense_visits, (unsigned long long)ordinary_visits);
}
#define HC_DENSE_COUNT(name) (name++)
#else
#define HC_DENSE_COUNT(name) ((void)0)
#endif

static forceinline struct hc_dense_view
hc_dense_insert(struct hc_matchfinder *mf, u32 key, u32 position,
                hc_bucket_t bucket)
{
	s32 first = (mf_pos_t)bucket;
	s32 fourth = (mf_pos_t)(bucket >> 48);
	struct hc_dense_view view = { 0 };
	if ((s32)position - fourth > HC_DENSE_RADIUS)
		return view;

	u32 index = (key ^ (key >> HC_DENSE_ORDER)) & (HC_DENSE_SIZE - 1);
	struct hc_dense_bucket *slot = &mf->dense[index];
	u64 absolute = mf->dense_epoch + position;
	u64 newest = absolute - (u32)((s32)position - first);
	if (!slot->count || slot->owner != key || slot->newest != newest) {
		/*
		 * Capture only the four positions already loaded. If a live
		 * slot missed an insertion or was displaced, matching the
		 * absolute newest position rules out reusing the old list.
		 */
		slot->owner = key;
		slot->count = 4;
		slot->cursor = 4;
		slot->positions[0] = (u32)(mf->dense_epoch + fourth);
		slot->positions[1] = (u32)(mf->dense_epoch + (mf_pos_t)(bucket >> 32));
		slot->positions[2] = (u32)(mf->dense_epoch + (mf_pos_t)(bucket >> 16));
		slot->positions[3] = (u32)newest;
		HC_DENSE_COUNT(dense_admissions);
	}
	view.positions = slot->positions;
	view.cursor = slot->cursor;
	/* The current insertion may overwrite the oldest saved position. */
	view.count = MIN(slot->count, HC_DENSE_RING - 1);
	slot->positions[slot->cursor] = (u32)absolute;
	slot->cursor = (slot->cursor + 1) & (HC_DENSE_RING - 1);
	slot->count = view.count + 1;
	slot->newest = absolute;
	HC_DENSE_COUNT(dense_updates);
	return view;
}

"""


SNAPSHOT = r"""
/* Catch up the list only on a probe. The current four heads either
 * overlap the saved list at a known position or seed a fresh list. */
static forceinline struct hc_dense_view
hc_dense_snapshot(struct hc_matchfinder *mf, u32 key, u32 position,
                  hc_bucket_t bucket)
{
	mf_pos_t fourth = (mf_pos_t)(bucket >> 48);
	struct hc_dense_view view = { 0 };
	if ((s32)position - fourth > HC_DENSE_RADIUS)
		return view;

	u32 index = (key ^ (key >> HC_DENSE_ORDER)) & (HC_DENSE_SIZE - 1);
	struct hc_dense_bucket *slot = &mf->dense[index];
	u64 epoch = mf->dense_epoch;
	u64 newest = epoch + (mf_pos_t)bucket;
	unsigned added = 4;
	if (slot->count && slot->owner == key) {
		u64 newer = bucket;
		for (unsigned i = 0; i < 4; i++, newer >>= 16) {
			if (slot->newest == epoch + (mf_pos_t)newer) {
				added = i;
				break;
			}
		}
	}
	if (added == 4) {
		slot->owner = key;
		slot->count = 0;
		slot->cursor = 0;
		HC_DENSE_COUNT(dense_admissions);
	}

	unsigned cursor = slot->cursor;
	for (unsigned i = added; i; i--) {
		mf_pos_t member = (mf_pos_t)(bucket >> ((i - 1) * 16));
		slot->positions[cursor] = (u32)(epoch + member);
		cursor = (cursor + 1) & (HC_DENSE_RING - 1);
		HC_DENSE_COUNT(dense_updates);
	}
	slot->newest = newest;
	slot->cursor = cursor;
	slot->count = MIN(HC_DENSE_RING, slot->count + added);
	view.positions = slot->positions;
	view.cursor = cursor;
	view.count = slot->count;
	return view;
}
"""

WALK = r"""
	unsigned spent = max_search_depth - remaining;
	if (dense.count > spent + 3) {
		unsigned count = MIN(remaining, dense.count - spent);
		unsigned cursor = dense.cursor - spent;
		u32 absolute = (u32)(mf->dense_epoch + cur_pos);
		s32 last = 0;
		remaining -= count;
		do {
			u32 distance = absolute - dense.positions[--cursor & (HC_DENSE_RING - 1)];
			if (distance >= MATCHFINDER_WINDOW_SIZE)
				goto out;
			last = (s32)cur_pos - (s32)distance;
			matchptr = in_next - distance;
			HC_DENSE_COUNT(dense_visits);
			if (load_u32_unaligned(matchptr + tail_offset) == tail &&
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
		} while (--count);
		if (!remaining)
			goto out;
		/* The original chain resumes immediately behind this position. */
		bucket = hc_bucket_read(&mf->next_tab[(u32)last & (MATCHFINDER_WINDOW_SIZE - 1)]);
		lanes_left = HC_BUCKET_WIDTH;
	}
"""


def transform(source, once, snapshot=False, late=False):
    source = once(source, "struct MATCHFINDER_ALIGNED hc_matchfinder  {",
                  TYPES + "struct MATCHFINDER_ALIGNED hc_matchfinder  {")
    source = once(source,
                  "\tstruct hc_bucket_slots next_tab[MATCHFINDER_WINDOW_SIZE];\n};",
                  "\tstruct hc_bucket_slots next_tab[MATCHFINDER_WINDOW_SIZE];" + FIELDS + "};")
    if snapshot:
        leader = RECORD[:RECORD.index("static forceinline struct hc_dense_view")]
        update = leader + SNAPSHOT
    else:
        update = RECORD
    source = once(source, "/* Prepare the matchfinder for a new input buffer.  */",
                  update + "\n/* Prepare the matchfinder for a new input buffer.  */")
    source = once(source, "\tmatchfinder_init((mf_pos_t *)mf, HC_MATCHFINDER_TOTAL_HASH_SIZE);",
                  "\tmatchfinder_init((mf_pos_t *)mf, HC_MATCHFINDER_TOTAL_HASH_SIZE);\n"
                  "\tmf->dense_epoch = 0;\n\tmemset(mf->dense, 0, sizeof(mf->dense));")
    source = once(source,
        "\tSTATIC_ASSERT(sizeof(*mf) % MATCHFINDER_SIZE_ALIGNMENT == 0);\n\n"
        "\tmatchfinder_rebase((mf_pos_t *)mf, sizeof(*mf));",
        "\tSTATIC_ASSERT(offsetof(struct hc_matchfinder, dense_epoch) % MATCHFINDER_SIZE_ALIGNMENT == 0);\n"
        "\tmatchfinder_rebase((mf_pos_t *)mf, offsetof(struct hc_matchfinder, dense_epoch));\n"
        "\tmf->dense_epoch += MATCHFINDER_WINDOW_SIZE;")
    if not late:
        record = "hc_dense_snapshot" if snapshot else "hc_dense_insert"
        source = once(source, "\n\thc_bucket_write(&mf->next_tab[cur_pos], bucket);\n",
                      "\n\thc_bucket_write(&mf->next_tab[cur_pos], bucket);\n"
                      f"\tstruct hc_dense_view dense = {record}(mf, hash4, cur_pos, bucket);\n")
    if not snapshot:
        source = once(source, "\n\t\thc_bucket_write(&mf->next_tab[cur_pos], bucket);\n",
                      "\n\t\thc_bucket_write(&mf->next_tab[cur_pos], bucket);\n"
                      "\t\t(void)hc_dense_insert(mf, hash4, cur_pos, bucket);\n")
    marker = "\t/* Refill after walking every member of the packet, including failures. */"
    walk = WALK
    if late:
        walk = r"""
	struct hc_dense_view dense = { 0 };
	if (remaining >= 8) {
		hc_bucket_t saved = hc_bucket_read(&mf->next_tab[cur_pos]);
		dense = hc_dense_snapshot(mf, hash4, cur_pos, saved);
	}
""" + walk
    source = once(source, marker, walk + "\n" + marker)
    start = source.index(marker)
    end = source.index("\nout:\n\t*offset_ret", start)
    tail = source[start:end]
    tail = once(tail, "\t\tmatchptr = &in_base[candidate];",
                "\t\tHC_DENSE_COUNT(ordinary_visits);\n\t\tmatchptr = &in_base[candidate];")
    return source[:start] + tail + source[end:]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("dense-tail", "dense-census", "dense-snapshot", "snapshot-census",
                                         "late-snapshot", "late-census"))
    args = parser.parse_args()
    # Use the same build inputs and flags as the gap packet diagnostic.
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    output = stage / args.mode
    output.mkdir(exist_ok=True)
    base = root / "reference-four-exact"
    reference = lab.parent / "level6-evidence/libdeflate-reference"
    host = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = host / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    once = run_path(str(root / "shared-history-packets/build.py"))["replace_once"]
    copytree(base / "lib", output / "lib", dirs_exist_ok=True)
    for name in ("common_defs.h", "libdeflate.h", "deploy.h"):
        copy2(base / name, output / name)
    header = output / "lib/hc_matchfinder.h"
    late = args.mode in ("late-snapshot", "late-census")
    snapshot = late or args.mode in ("dense-snapshot", "snapshot-census")
    header.write_text(transform(header.read_text(), once, snapshot=snapshot, late=late))
    cc = ["/usr/bin/clang", "-arch", "arm64", "-O2", "-DNDEBUG", "-std=gnu11",
          "-mmacosx-version-min=15.0", "-I", output,
          "-DHC_DENSE_ORDER=11", "-DHC_DENSE_RADIUS=4096",
          f"-DHC_DENSE_COUNTS={int(args.mode.endswith('-census'))}"]
    run([*cc, "-c", output / "lib/deflate_compress.c", "-o", output / "encoder.o"], check=True)
    run([*cc, "-Wl,-dead_strip", lab / "fixture-host.o", output / "encoder.o", base / "driver.o",
         reference / "libdeflate-alloc.o", reference / "libdeflate-arm.o", allocator,
         "-o", output / "worker"], check=True)


if __name__ == "__main__":
    main()
