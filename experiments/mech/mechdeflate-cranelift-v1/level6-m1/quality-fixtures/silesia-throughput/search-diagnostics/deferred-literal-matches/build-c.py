"""Recover short copies among bytes already selected as literals."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copyfile, copytree
from subprocess import run
import re


MATCH_CANDIDATE = r"""
static forceinline u32
hc_literal_candidate(const u8 *query, const u8 *base, mf_pos_t cutoff,
		     u32 position, u32 maximum, u32 saved_short)
{
	u32 wanted = load_u24_unaligned(query);
	for (unsigned i = 0; i < 2; i++, saved_short >>= 16) {
		mf_pos_t node = (mf_pos_t)saved_short;
		if (node <= cutoff)
			break;
		u32 distance = position - node;
		if (distance > 8192)
			break;
		if (load_u24_unaligned(base + node) == wanted) {
#if HC_RECOVER_MAX > 3
			u32 length = lz_extend(query, base + node, 3,
					       MIN(maximum, HC_RECOVER_MAX));
#else
			u32 length = 3;
#endif
			return (length << 16) | distance;
		}
	}
	return 0;
}

"""

COUNTERS = r"""
#if HC_RECOVER_COUNT
static u64 l6_recovered_matches, l6_recovered_literal_bytes, l6_postponed_candidates;
__attribute__((destructor))
static void
l6_report_recovered(void)
{
	fprintf(stderr, "literal-copy-count %llu %llu %llu\n",
		(unsigned long long)l6_postponed_candidates,
		(unsigned long long)l6_recovered_matches,
		(unsigned long long)l6_recovered_literal_bytes);
}
#endif

"""

REWRITE = r"""
struct l6_literal_copy {
	const u8 *start;
	u32 width;
	u32 distance;
};

static forceinline void
l6_recover_literal_copy(struct libdeflate_compressor *c, const struct deflate_lens *prices,
			const u8 *at, u32 candidate, struct l6_literal_copy *pending,
			struct deflate_sequence **seq)
{
	if (pending->width) {
		if (at + 1 == pending->start + pending->width) {
			ASSERT((*seq)->litrunlen_and_length >= pending->width);
			for (u32 i = 0; i < pending->width; i++)
				c->freqs.litlen[pending->start[i]]--;
			(*seq)->litrunlen_and_length -= pending->width;
			deflate_choose_match(c, pending->width, pending->distance, false, seq);
#if HC_RECOVER_COUNT
			l6_recovered_matches++;
			l6_recovered_literal_bytes += pending->width;
#endif
			pending->width = 0;
		}
		return;
	}
	if (!candidate)
		return;

	u32 length = candidate >> 16;
	u32 distance = (u16)candidate;
	unsigned literals = 0;
	for (u32 i = 0; i < length; i++)
		literals += l6_literal_bits(prices, at[i]);
	if (literals < l6_match_bits(prices, length, distance) + HC_RECOVER_MARGIN)
		return;
	pending->start = at;
	pending->width = length;
	pending->distance = distance;
#if HC_RECOVER_COUNT
	l6_postponed_candidates++;
#endif
}

"""


def modify_header(text, once):
    where = text.index('static forceinline u32\nhc_matchfinder_longest_match(')
    text = text[:where] + MATCH_CANDIDATE + text[where:]
    text = once(text, 'u32 * const offset_ret)\n{', 'u32 * const offset_ret, u32 *literal_candidate)\n{')
    text = once(text, '\tu32 short_nodes = mf->hash3_tab[hash3];', '\tshort_nodes = mf->hash3_tab[hash3];')
    text = once(text, '\tconst u8 *best_matchptr = in_next;',
                '\tconst u8 *best_matchptr = in_next;\n\tu32 short_nodes = 0;')
    return once(text, 'out:\n\t*offset_ret = in_next - best_matchptr;', """out:
	if (literal_candidate && max_len >= 5 && best_matchptr == in_next)
		*literal_candidate = hc_literal_candidate(in_next, in_base, cutoff,
							  cur_pos, max_len, short_nodes);
	*offset_ret = in_next - best_matchptr;""")


def modify_encoder(text, once, cost):
    text, count = re.subn(r'(hc_matchfinder_longest_match\([\s\S]*?&(?:cur_offset|next_offset|offset))\);',
                          r'\1, NULL);', text)
    assert count == 4
    mark = 'static forceinline void\ndeflate_compress_lazy_generic('
    start = text.index(mark)
    stop = text.index('\n/*\n * This is the "lazy" DEFLATE compressor.', start)
    body = text[start:stop]
    marker = '\t\tconst u8 * const in_block_begin = in_next;'
    body = once(body, marker, marker + """
		const struct deflate_lens * const prices = in_block_begin == in ?
			&c->static_codes.lens : &c->codes.lens;
		struct l6_literal_copy pending = {0};""")
    marker = '\t\t\tu32 cur_offset;'
    body = once(body, marker, marker + '\n\t\t\tu32 literal_candidate = 0;')
    body = once(body, '&cur_offset, NULL);', '&cur_offset, pending.width ? NULL : &literal_candidate);')
    marker = """				deflate_choose_literal(c, *in_next++, true,
						       seq);
				continue;
			}
			in_next++;"""
    body = once(body, marker, """				deflate_choose_literal(c, *in_next++, true,
						       seq);
				l6_recover_literal_copy(c, prices, in_next - 1,
							literal_candidate, &pending, &seq);
				continue;
			}
			pending.width = 0;
			in_next++;""")
    # Keep the previously used pricing logic for literals and match symbols.
    helper_end = cost.index('static forceinline bool\nl6_prefer_next(')
    return '#if HC_RECOVER_COUNT\n#include <stdio.h>\n#endif\n' + text[:start] + (
        cost[:helper_end] + COUNTERS + REWRITE + body + text[stop:])


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('three', 'short'))
    cli.add_argument('--census', action='store_true')
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / (args.mode + ('-census' if args.census else ''))
    out.mkdir()

    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    baseline = root / 'shared-history-packets/paired3'
    packed = root / 'reference-four-exact'
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    once = run_path(str(root / 'shared-history-packets/build.py'))['replace_once']
    cost = run_path(str(root / 'prototype-lazy-literal-cost.py'))['COST']
    copytree(baseline / 'lib', out / 'lib')
    for file in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(baseline / file, out / file)
    header = out / 'lib/hc_matchfinder.h'
    encoder = out / 'lib/deflate_compress.c'
    header.write_text(modify_header(header.read_text(), once))
    encoder.write_text(modify_encoder(encoder.read_text(), once, cost))

    cc = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
          '-mmacosx-version-min=15.0', '-I', out,
          f'-DHC_RECOVER_MAX={3 if args.mode == "three" else 8}',
          '-DHC_RECOVER_MARGIN=3', f'-DHC_RECOVER_COUNT={int(args.census)}']
    run([*cc, '-c', encoder, '-o', out / 'encoder.o'], check=True)
    run([*cc, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', packed / 'driver.o',
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
