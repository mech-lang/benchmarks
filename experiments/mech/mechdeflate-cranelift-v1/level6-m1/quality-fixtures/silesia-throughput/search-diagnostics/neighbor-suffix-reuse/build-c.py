"""Build exact C diagnostics for reusing negative suffix comparisons."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copy2, copytree
from subprocess import run


CACHE = r"""
#define HC_REUSE_SIZE (1U << HC_REUSE_ORDER)
#if HC_REUSE_CENSUS
#define HC_REUSE_COUNT(mf, member) ((mf)->reuse_##member++)
#else
#define HC_REUSE_COUNT(mf, member) ((void)0)
#endif

static forceinline bool
hc_reuse_suffix(struct hc_matchfinder *mf, const u8 *query,
                unsigned distance, const u8 *candidate, u32 expected)
{
	/*
	 * A suffix can fail even when the four-byte prefix changes. If an
	 * already observed mismatch at this distance lies in the requested
	 * word, that word cannot match either. A tag miss falls back to the
	 * same byte comparison as the original search.
	 */
	HC_REUSE_COUNT(mf, visits);
	uintptr_t at = (uintptr_t)query;
	unsigned slot = distance & (HC_REUSE_SIZE - 1);
	u64 saved = mf->reuse_suffix[slot];
	unsigned tag = saved & 0x7fff;
	/* Save the last differing byte, which stays useful as the
	 * next search's suffix moves forward. */
	uintptr_t mismatch = saved >> 15;
	bool known = tag == distance && mismatch - at < 4;

#if HC_REUSE_CENSUS
	bool at_same_query = mf->reuse_query[slot] == at;
	u32 diff = load_u32_unaligned(candidate) ^ expected;
	if (known) {
		if (unlikely(!diff))
			abort();
		HC_REUSE_COUNT(mf, covered);
		if (at_same_query)
			HC_REUSE_COUNT(mf, same_start);
	}
#else
	if (known)
		return false;
	u32 diff = load_u32_unaligned(candidate) ^ expected;
#endif
	if (diff) {
		unsigned byte = (31U - (unsigned)__builtin_clz(diff)) >> 3;
		mf->reuse_suffix[slot] = ((u64)(at + byte) << 15) | distance;
#if HC_REUSE_CENSUS
		mf->reuse_query[slot] = at;
#endif
		HC_REUSE_COUNT(mf, mismatches);
		return false;
	}
	return true;
}
"""

FIELDS = r"""

	/* Addresses are truncated only after proving they fit in the field. */
	u64 reuse_suffix[1U << HC_REUSE_ORDER];
#if HC_REUSE_CENSUS
	uintptr_t reuse_query[1U << HC_REUSE_ORDER];
	u64 reuse_visits;
	u64 reuse_covered;
	u64 reuse_same_start;
	u64 reuse_mismatches;
#endif
"""

INIT = r"""
	memset(mf->reuse_suffix, 0, sizeof(mf->reuse_suffix));
#if HC_REUSE_CENSUS
	memset(mf->reuse_query, 0, sizeof(mf->reuse_query));
	mf->reuse_visits = 0;
	mf->reuse_covered = 0;
	mf->reuse_same_start = 0;
	mf->reuse_mismatches = 0;
#endif
"""


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def transform_header(source):
    source = replace_once(
        source,
        "\tstruct hc_bucket_slots next_tab[MATCHFINDER_WINDOW_SIZE];\n};",
        "\tstruct hc_bucket_slots next_tab[MATCHFINDER_WINDOW_SIZE];" + FIELDS + "};",
    )
    source = replace_once(source, "/* Prepare the matchfinder for a new input buffer.  */",
                          CACHE + "\n/* Prepare the matchfinder for a new input buffer.  */")
    source = replace_once(source, "\tmatchfinder_init((mf_pos_t *)mf, HC_MATCHFINDER_TOTAL_HASH_SIZE);",
                          "\tmatchfinder_init((mf_pos_t *)mf, HC_MATCHFINDER_TOTAL_HASH_SIZE);" + INIT)
    source = replace_once(source,
        "\tSTATIC_ASSERT(sizeof(*mf) % MATCHFINDER_SIZE_ALIGNMENT == 0);\n"
        "\n\tmatchfinder_rebase((mf_pos_t *)mf, sizeof(*mf));",
        "\tconst size_t index_size = offsetof(struct hc_matchfinder, reuse_suffix);\n"
        "\tSTATIC_ASSERT(offsetof(struct hc_matchfinder, reuse_suffix) % MATCHFINDER_SIZE_ALIGNMENT == 0);\n"
        "\tmatchfinder_rebase((mf_pos_t *)mf, index_size);")
    return replace_once(source,
        "load_u32_unaligned(matchptr + tail_offset) == tail &&",
        "(likely((uintptr_t)in_next < (UINT64_C(1) << 49) - DEFLATE_MAX_MATCH_LEN)\n"
        "\t\t    ? hc_reuse_suffix(mf, in_next + tail_offset, in_next - matchptr,\n"
        "\t\t                       matchptr + tail_offset, tail)\n"
        "\t\t    : load_u32_unaligned(matchptr + tail_offset) == tail) &&")


def transform_census_encoder(source):
    # The diagnostic host invokes this print only for one verified encode.
    start = source.index("deflate_compress_lazy_generic(")
    stop = source.index("\n}\n", start)
    lazy = source[start:stop]
    at = lazy.rindex("\n\t} while ")
    end = lazy.index(";", at) + 1
    code = r"""
	fprintf(stderr, "neighbor-suffix-reuse %llu %llu %llu %llu\n",
	        (unsigned long long)c->p.g.hc_mf.reuse_visits,
	        (unsigned long long)c->p.g.hc_mf.reuse_covered,
	        (unsigned long long)c->p.g.hc_mf.reuse_same_start,
	        (unsigned long long)c->p.g.hc_mf.reuse_mismatches);
"""
    return "#include <stdlib.h>\n#include <stdio.h>\n" + source[:start] + lazy[:end] + code + lazy[end:] + source[stop:]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("census", "cache-10", "cache-12", "cache-15"))
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    base = root / "reference-four-exact"
    reference = lab.parent / "level6-evidence/libdeflate-reference"
    host = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = host / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    output = stage / args.mode
    output.mkdir(exist_ok=True)
    copytree(base / "lib", output / "lib", dirs_exist_ok=True)
    for name in ("common_defs.h", "libdeflate.h", "deploy.h"):
        copy2(base / name, output / name)

    header = output / "lib/hc_matchfinder.h"
    header.write_text(transform_header(header.read_text()))
    encoder = output / "lib/deflate_compress.c"
    census = args.mode == "census"
    order = 15 if census else int(args.mode.split("-")[1])
    if census:
        encoder.write_text(transform_census_encoder(encoder.read_text()))
    cc = ["/usr/bin/clang", "-arch", "arm64", "-O2", "-DNDEBUG", "-std=gnu11",
          "-mmacosx-version-min=15.0", "-I", output,
          f"-DHC_REUSE_CENSUS={int(census)}", f"-DHC_REUSE_ORDER={order}"]
    run([*cc, "-c", encoder, "-o", output / "encoder.o"], check=True)
    run([*cc, "-Wl,-dead_strip", lab / "fixture-host.o", output / "encoder.o", base / "driver.o",
         reference / "libdeflate-alloc.o", reference / "libdeflate-arm.o", allocator,
         "-o", output / "worker"], check=True)


if __name__ == "__main__":
    main()
