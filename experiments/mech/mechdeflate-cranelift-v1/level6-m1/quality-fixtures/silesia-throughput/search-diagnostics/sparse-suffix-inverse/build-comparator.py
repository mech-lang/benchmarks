"""Test complete sparse suffix buckets as a certificate for ending an exact search."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copyfile, copytree
from subprocess import run


COUNTERS = r"""
#if HC_INVERSE_CENSUS
#include <stdio.h>
static u64 inverse_queries, inverse_admitted, inverse_sparse;
static u64 inverse_proven, inverse_prefix_visits, inverse_saved_visits;

__attribute__((destructor))
static void
hc_report_inverse(void)
{
	fprintf(stderr, "inverse-counts %llu %llu %llu %llu %llu %llu\n",
		(unsigned long long)inverse_queries,
		(unsigned long long)inverse_admitted,
		(unsigned long long)inverse_sparse,
		(unsigned long long)inverse_proven,
		(unsigned long long)inverse_prefix_visits,
		(unsigned long long)inverse_saved_visits);
}
#define HC_INVERSE_COUNT(field) (++field)
#else
#define HC_INVERSE_COUNT(field) ((void)0)
#endif

"""

PROOF = r"""
/*
 * A match exceeding best_len must occur in both hash buckets. If the
 * suffix bucket fits in one packet, test its complete live range instead
 * of visiting the larger prefix chain.
 */
static forceinline bool
hc_inverse_rules_out(const struct hc_matchfinder *mf, const u8 *base,
		     u32 position, s32 cutoff, hc_bucket_t prefix,
		     unsigned prefix_lanes, u32 remaining, u32 seq4,
		     u32 tail_offset, u32 tail)
{
	s32 first = (mf_pos_t)prefix;
	s32 upper_suffix = first + (s32)tail_offset;
	s32 lower_suffix = cutoff + (s32)tail_offset;

	HC_INVERSE_COUNT(inverse_queries);
	if (first <= cutoff || remaining < 8 || upper_suffix > (s32)position)
		return false;
#if HC_INVERSE_DENSE
	if (prefix_lanes < 3 || (mf_pos_t)(prefix >> 32) <= cutoff)
		return false;
#endif
	HC_INVERSE_COUNT(inverse_admitted);
	u32 hash = lz_hash(tail, HC_MATCHFINDER_HASH4_ORDER);
	hc_bucket_t suffix = hc_bucket_read(&mf->hash4_tab[hash]);
	if ((mf_pos_t)(suffix >> 48) > lower_suffix)
		return false;

	HC_INVERSE_COUNT(inverse_sparse);
	for (unsigned i = 0; i < 3; i++, suffix >>= 16) {
		s32 at = (mf_pos_t)suffix;
		if (at <= lower_suffix)
			break;
		if (at > upper_suffix)
			continue;
		s32 candidate = at - (s32)tail_offset;
		/* A zero-crossing can refer to the first epoch. Defer that
		 * case to the usual walk without reading before the input. */
		if ((at >= 0 && candidate < 0) ||
		    load_u32_unaligned(&base[candidate]) == seq4)
			return false;
	}

	HC_INVERSE_COUNT(inverse_proven);
	return true;
}

"""

CERTIFICATE = """hc_inverse_rules_out(mf, in_base, cur_pos, cutoff,
				   bucket, lanes_left, remaining, seq4, tail_offset, tail)"""


def transform(header, once, census):
    helper_at = '/* Prepare the matchfinder for a new input buffer.  */'
    header = once(header, helper_at, COUNTERS + PROOF + helper_at)
    start = header.index('\tu32 tail_offset = best_len - 3;')
    end = header.index('\nout:', start)
    walk = header[start:end]
    marker = '\tu32 tail = load_u32_unaligned(in_next + tail_offset);'
    probe = f'bool rules_out = {CERTIFICATE};' if census else f'if ({CERTIFICATE})\n\t\tgoto out;'
    walk = once(walk, marker, marker + '\n\t' + probe)
    marker = '\t\t\t\ttail = load_u32_unaligned(in_next + tail_offset);'
    probe = f'rules_out = {CERTIFICATE};' if census else f'if ({CERTIFICATE})\n\t\t\t\t\tgoto out;'
    walk = once(walk, marker, marker + '\n\t\t\t\t' + probe)
    if census:
        marker = '\t\tmatchptr = &in_base[candidate];'
        walk = once(walk, marker, '\t\tHC_INVERSE_COUNT(inverse_prefix_visits);\n'
                    '\t\tif (rules_out)\n\t\t\tHC_INVERSE_COUNT(inverse_saved_visits);\n' + marker)
    return header[:start] + walk + header[end:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('inverse', 'inverse-dense', 'inverse-count'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / args.mode
    out.mkdir()
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    packed = root / 'reference-four-exact'
    once = run_path(str(root / 'shared-history-packets/build.py'))['replace_once']
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    copytree(packed / 'lib', out / 'lib')
    for file in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(packed / file, out / file)
    path = out / 'lib/hc_matchfinder.h'
    census = args.mode.endswith('-count')
    dense = args.mode.endswith('-dense')
    path.write_text(transform(path.read_text(), once, census))
    cc = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
          '-mmacosx-version-min=15.0', '-I', out,
          f'-DHC_INVERSE_CENSUS={int(census)}', f'-DHC_INVERSE_DENSE={int(dense)}']
    run([*cc, '-c', out / 'lib/deflate_compress.c', '-o', out / 'encoder.o'], check=True)
    run([*cc, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', packed / 'driver.o',
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
