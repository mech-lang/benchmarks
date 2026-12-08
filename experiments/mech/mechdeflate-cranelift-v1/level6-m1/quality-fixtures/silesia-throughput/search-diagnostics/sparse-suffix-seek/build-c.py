"""Test a complete sparse suffix bucket with exact packet-based prefix seeks."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile, copytree
from subprocess import run


SUFFIX = r"""
/*
 * Leave the prefix packet at target and deduct all earlier positions in
 * the original search order. Consume full packets using only their
 * oldest position before inspecting the packet containing the target.
 */
static forceinline bool
hc_seek_prefix(const struct hc_matchfinder *mf, s32 cutoff, s32 target,
	       hc_bucket_t *bucket, unsigned *lanes, u32 *remaining)
{
	while (*remaining != 0 && (mf_pos_t)*bucket > cutoff) {
		unsigned batch = MIN(*remaining, *lanes);
		s32 oldest = (mf_pos_t)(*bucket >> ((batch - 1) * 16));
		if (oldest <= target) {
			for (unsigned i = 0; i < batch; i++) {
				s32 at = (mf_pos_t)(*bucket >> (i * 16));
				if (at == target) {
					*bucket >>= i * 16;
					*lanes -= i;
					*remaining -= i;
					return true;
				}
				if (at < target)
					return false;
			}
			return false;
		}
		*remaining -= batch;
		if (*remaining == 0)
			return false;
		*bucket = hc_bucket_read(&mf->next_tab[oldest & (MATCHFINDER_WINDOW_SIZE - 1)]);
		*lanes = HC_BUCKET_WIDTH;
	}
	return false;
}

/*
 * A candidate that improves the initial length must match its initial
 * suffix, even when an intervening candidate raises the length again.
 * Evaluate a complete sparse bucket in the original chronological order.
 * Speculative work stays local until the whole proof succeeds.
 */
static forceinline bool
hc_seek_sparse_suffix(const struct hc_matchfinder *mf, const u8 *base,
		      const u8 *input, u32 position, s32 cutoff, hc_bucket_t prefix,
		      unsigned lanes, u32 remaining, u32 seq4, u32 start_tail,
		      u32 tail_word, u32 max_len, u32 nice_len, u32 *best_len,
		      const u8 **best_match)
{
	s32 first = (mf_pos_t)prefix;
	s32 upper = first + (s32)start_tail;
	s32 lower = cutoff + (s32)start_tail;
	if (first <= cutoff || remaining < HC_SEEK_MIN_DEPTH || upper > (s32)position ||
	    lanes < 3 || (mf_pos_t)(prefix >> 32) <= cutoff)
		return false;

	u32 tail_hash = lz_hash(get_unaligned_le32(input + start_tail),
			       HC_MATCHFINDER_HASH4_ORDER);
	hc_bucket_t suffix = hc_bucket_read(&mf->hash4_tab[tail_hash]);
	if ((mf_pos_t)(suffix >> 48) > lower)
		return false;

	u32 longest = *best_len;
	const u8 *winner = *best_match;
	for (unsigned i = 0; i < 3; i++, suffix >>= 16) {
		s32 at = (mf_pos_t)suffix;
		if (at <= lower)
			break;
		if (at > upper)
			continue;
		s32 target = at - (s32)start_tail;
		/* A nonpositive position can involve the initial seed or
		 * a prior epoch. Use the original walk for those cases. */
		if (target <= 0)
			return false;
		if (load_u32_unaligned(&base[at]) != tail_word ||
		    load_u32_unaligned(&base[target]) != seq4)
			continue;
		if (!hc_seek_prefix(mf, cutoff, target, &prefix, &lanes, &remaining))
			return false;
		u32 length = lz_extend(input, &base[target], 4, max_len);
		if (length > longest) {
			longest = length;
			winner = &base[target];
			if (longest >= nice_len)
				break;
		}
		if (--remaining == 0)
			break;
		if (--lanes) {
			prefix >>= 16;
		} else {
			prefix = hc_bucket_read(&mf->next_tab[target & (MATCHFINDER_WINDOW_SIZE - 1)]);
			lanes = HC_BUCKET_WIDTH;
		}
	}
	*best_len = longest;
	*best_match = winner;
	return true;
}

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('seek', 'seek-deep'))
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    original = root / 'reference-four-exact'
    pins = lab.parent / 'level6-evidence/libdeflate-reference'
    suite = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = suite / 'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    out = stage / args.mode
    out.mkdir()
    copytree(original / 'lib', out / 'lib')
    for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(original / name, out / name)
    header = out / 'lib/hc_matchfinder.h'
    source = header.read_text()
    source = once(source, '/* Prepare the matchfinder for a new input buffer.  */',
                  SUFFIX + '/* Prepare the matchfinder for a new input buffer.  */')
    source = once(source, '\tu32 tail = load_u32_unaligned(in_next + tail_offset);',
                  '\tu32 tail = load_u32_unaligned(in_next + tail_offset);\n'
                  '\tif (hc_seek_sparse_suffix(mf, in_base, in_next, cur_pos, cutoff, bucket,\n'
                  '\t\t\t\t lanes_left, remaining, seq4, tail_offset, tail,\n'
                  '\t\t\t\t max_len, nice_len, &best_len, &best_matchptr))\n'
                  '\t\tgoto out;')
    header.write_text(source)
    depth = 16 if args.mode == 'seek-deep' else 8
    clang = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
             '-mmacosx-version-min=15.0', '-I', out, f'-DHC_SEEK_MIN_DEPTH={depth}']
    run([*clang, '-c', out / 'lib/deflate_compress.c', '-o', out / 'encoder.o'], check=True)
    run([*clang, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', original / 'driver.o',
         pins / 'libdeflate-alloc.o', pins / 'libdeflate-arm.o', allocator, '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
