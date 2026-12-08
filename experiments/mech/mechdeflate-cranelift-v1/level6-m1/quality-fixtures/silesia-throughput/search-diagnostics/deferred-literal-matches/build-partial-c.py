"""Test partial deferred copies and reuse of a recent offset."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copyfile, copytree
from subprocess import run


PARTIAL = r"""
static forceinline void
l6_finish_pending_copy(struct libdeflate_compressor *c, const struct deflate_lens *prices,
		       const u8 *next, struct l6_literal_copy *pending,
		       struct deflate_sequence **seq)
{
	if (pending->width && *seq + 1 < &c->p.g.sequences[SEQ_STORE_LENGTH]) {
		u32 available = next - pending->start;
		if (available >= 3 && available < pending->width) {
			unsigned bits = 0;
			for (u32 i = 0; i < available; i++)
				bits += l6_literal_bits(prices, pending->start[i]);
			if (bits >= l6_match_bits(prices, available, pending->distance) + HC_RECOVER_MARGIN) {
				pending->width = available;
				l6_recover_literal_copy(c, prices, next - 1, 0, pending, seq);
			}
		}
	}
}
"""

RECENT = r"""
static forceinline u32
l6_recent_literal_copy(const struct libdeflate_compressor *c, const u8 *at,
		      u32 maximum, const struct deflate_sequence *seq)
{
	u32 literals = seq->litrunlen_and_length;
	/* Wait until after the first mismatch at the preceding copy. */
	if (literals < 2 || literals > 4 || seq == c->p.g.sequences || maximum < 5)
		return 0;
	u32 distance = seq[-1].offset;
	if (distance > 8192)
		return 0;
	const u8 *source = at - distance;
	if (load_u24_unaligned(source) != load_u24_unaligned(at))
		return 0;
	u32 length = lz_extend(at, source, 3, MIN(maximum, HC_RECOVER_MAX));
	return (length << 16) | distance;
}
"""


def transform(text, recent, once):
    start = text.index('static forceinline void\ndeflate_compress_lazy_generic(')
    end = text.index('\n/*\n * This is the "lazy" DEFLATE compressor.', start)
    lazy = text[start:end]
    marker = '\t\t\tpending.width = 0;\n\t\t\tin_next++;'
    lazy = once(lazy, marker, '\t\t\tl6_finish_pending_copy(c, prices, in_next, &pending, &seq);\n' + marker)
    marker = '\t\tdeflate_make_huffman_codes(&c->freqs, &c->codes);'
    lazy = once(lazy, marker, '\t\tl6_finish_pending_copy(c, prices, in_next, &pending, &seq);\n' + marker)
    code = PARTIAL
    if recent:
        code += RECENT
        marker = '\t\t\t\tl6_recover_literal_copy(c, prices, in_next - 1,'
        lazy = once(lazy, marker, """				if (!pending.width && !literal_candidate)
					literal_candidate = l6_recent_literal_copy(c, in_next - 1, max_len, seq);
""" + marker)
    return text[:start] + code + '\n' + lazy + text[end:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('partial', 'recent'))
    cli.add_argument('--census', action='store_true')
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / (args.mode + ('-census' if args.census else ''))
    out.mkdir()
    source = stage / 'short'
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    packed = root / 'reference-four-exact'
    host = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = host / 'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    once = run_path(str(root / 'shared-history-packets/build.py'))['replace_once']
    copytree(source / 'lib', out / 'lib')
    for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(source / name, out / name)
    encoder = out / 'lib/deflate_compress.c'
    encoder.write_text(transform(encoder.read_text(), args.mode == 'recent', once))
    compiler = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
                '-mmacosx-version-min=15.0', '-I', out, '-DHC_RECOVER_MAX=8',
                '-DHC_RECOVER_MARGIN=3', f'-DHC_RECOVER_COUNT={int(args.census)}']
    run([*compiler, '-c', encoder, '-o', out / 'encoder.o'], check=True)
    run([*compiler, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', packed / 'driver.o',
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
