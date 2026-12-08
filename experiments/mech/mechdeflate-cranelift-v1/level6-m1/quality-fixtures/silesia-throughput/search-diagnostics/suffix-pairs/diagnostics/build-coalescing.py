"""Test whether merging parsed matches recovers size from a shallow search."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copyfile, copytree
from subprocess import run


COALESCE = r"""
/*
 * Each sequence covers literals and then one match. Try replacing two adjacent
 * matches and their intervening literals with one contiguous backreference.
 */
static void
l6_coalesce_matches(struct deflate_freqs *freqs, const u8 *input_begin,
		    const u8 *block_begin, struct deflate_sequence *sequences)
{
	const u8 *cursor = block_begin;
	struct deflate_sequence *out = sequences;

	for (const struct deflate_sequence *in = sequences; ; in++) {
		u32 field = in->litrunlen_and_length;
		u32 right_len = field >> SEQ_LENGTH_SHIFT;
		u32 literals = field & SEQ_LITRUNLEN_MASK;

		if (!right_len) {
			out->litrunlen_and_length = field;
			return;
		}
		struct deflate_sequence right = *in;
		if (out != sequences && literals <= 4) {
			struct deflate_sequence *left = out - 1;
			u32 left_len = left->litrunlen_and_length >> SEQ_LENGTH_SHIFT;
			u32 total = left_len + literals + right_len;

			if (total <= DEFLATE_MAX_MATCH_LEN) {
				const u8 *start = cursor - left_len;
				u32 offset = 0;
				bool backward = right.offset <= (size_t)(start - input_begin);

				if (left->offset == right.offset) {
					if (memcmp(cursor, cursor - left->offset, literals) == 0)
						offset = left->offset;
				} else {
					/* Prefer the closer source when either reproduces the bytes. */
					if (right.offset < left->offset && backward &&
					    memcmp(start, start - right.offset, left_len + literals) == 0)
						offset = right.offset;
					if (!offset &&
					    memcmp(cursor, cursor - left->offset, literals + right_len) == 0)
						offset = left->offset;
					if (!offset && right.offset > left->offset && backward &&
					    memcmp(start, start - right.offset, left_len + literals) == 0)
						offset = right.offset;
				}

				if (offset) {
					for (u32 i = 0; i < literals; i++)
						freqs->litlen[cursor[i]]--;
					freqs->litlen[DEFLATE_FIRST_LEN_SYM + deflate_length_slot[left_len]]--;
					freqs->litlen[DEFLATE_FIRST_LEN_SYM + deflate_length_slot[right_len]]--;
					freqs->offset[left->offset_slot]--;
					freqs->offset[right.offset_slot]--;
					freqs->litlen[DEFLATE_FIRST_LEN_SYM + deflate_length_slot[total]]++;
					left->offset = offset;
					left->offset_slot = deflate_get_offset_slot(offset);
					freqs->offset[left->offset_slot]++;
					left->litrunlen_and_length =
						(left->litrunlen_and_length & SEQ_LITRUNLEN_MASK) |
						(total << SEQ_LENGTH_SHIFT);
					cursor += literals + right_len;
					continue;
				}
			}
		}

		*out++ = right;
		cursor += literals + right_len;
	}
}

"""


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--absorb', action='store_true')
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / ('coalesce-absorb' if args.absorb else 'coalesce-r1')
    out.mkdir()
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    baseline = root / 'direct-prefixes-reference-4-4'
    driver = root / 'reference-four-exact/driver.o'
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    replace = run_path(str(stage / 'build-diagnostic.py'))['replace_once']
    copytree(baseline / 'lib', out / 'lib')
    for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(baseline / name, out / name)
    source = out / 'lib/deflate_compress.c'
    source_text = source.read_text()
    start = source_text.index('static forceinline void\ndeflate_compress_lazy_generic(')
    stop = source_text.index('\n/*\n * This is the "lazy" DEFLATE compressor.', start)
    post_parse = ('\t\tl6_coalesce_matches(&c->freqs, in, in_block_begin, c->p.g.sequences);\n'
                  '\t\tdeflate_finish_block(c, os, in_block_begin,')
    coalesce = COALESCE
    if args.absorb:
        coalesce = replace(coalesce,
            'l6_coalesce_matches(struct deflate_freqs *freqs, const u8 *input_begin,',
            'l6_coalesce_matches(struct deflate_freqs *freqs, const struct deflate_lens *lens, const u8 *input_begin,')
        coalesce = replace(coalesce, 'if (out != sequences && literals <= 4) {',
                           'if (out != sequences && literals <= 8) {')
        coalesce = replace(coalesce, '\t\t\tif (total <= DEFLATE_MAX_MATCH_LEN) {',
                           '\t\t\tif (literals <= 4 && total <= DEFLATE_MAX_MATCH_LEN) {')
        coalesce = replace(coalesce,
            '\n\t\t}\n\n\t\t*out++ = right;',
            '\n\t\t\tif (literals)\n'
            '\t\t\t\tl6_absorb_literals(freqs, lens, input_begin, cursor, left, &right,\n'
            '\t\t\t\t\t\t   left_len, literals, right_len);\n\t\t}\n\n\t\t*out++ = right;')
        coalesce = (stage / 'absorb-literals.c.in').read_text() + coalesce
        post_parse = ('\t\tdeflate_make_huffman_codes(&c->freqs, &c->codes);\n'
                      '\t\tl6_coalesce_matches(&c->freqs, &c->codes.lens, in, in_block_begin, c->p.g.sequences);\n'
                      '\t\tdeflate_finish_block(c, os, in_block_begin,')
    lazy = replace(source_text[start:stop], '\t\tdeflate_finish_block(c, os, in_block_begin,', post_parse)
    source.write_text(source_text[:start] + coalesce + lazy + source_text[stop:])
    cc = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG', '-I', out]
    run([*cc, '-c', source, '-o', out / 'encoder.o'], check=True)
    run([*cc, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', driver,
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
