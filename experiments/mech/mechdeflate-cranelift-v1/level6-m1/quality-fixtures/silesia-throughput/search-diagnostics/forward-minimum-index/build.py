"""Build C diagnostics for a content-selected long-match index."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile, copytree
from subprocess import run


STATE = """struct hc_anchor_history {
	u64 newest;
	u64 previous;
};

"""
TABLE = """	/* Store absolute anchor positions, biased by one so zero is empty. */
	u64 anchor_window_start;
	u64 last_anchor;
	struct hc_anchor_history last_anchor_candidates;
	struct hc_anchor_history anchors[1UL << HC_ANCHOR_ORDER];
"""
REMEMBER = """/*
 * Matching runs of at least eleven bytes choose the same offset in their
 * first four positions. The two-byte ranks are ordered left to right on
 * ties. Consecutive windows can choose the same anchor, so record it once.
 */
static forceinline u64
hc_remember_anchor(struct hc_matchfinder *mf, const u8 *input, u64 position)
{
	u64 ranks = get_unaligned_le64(input);
	u32 rank0 = (u16)ranks * 4U;
	u32 rank1 = (u16)(ranks >> 8) * 4U + 1;
	u32 rank2 = (u16)(ranks >> 16) * 4U + 2;
	u32 rank3 = (u16)(ranks >> 24) * 4U + 3;
	u32 offset = MIN(MIN(rank0, rank1), MIN(rank2, rank3)) & 3;
	u64 selected = position + offset + 1;

	if (selected != mf->last_anchor) {
		u64 key = get_unaligned_le64(input + offset);
		u32 hash = lz_hash((u32)key ^ ((u32)(key >> 32) * 0xc2b2ae35U),
				   HC_ANCHOR_ORDER);
		struct hc_anchor_history *history = &mf->anchors[hash];

		mf->last_anchor_candidates = *history;
		history->previous = history->newest;
		history->newest = selected;
		mf->last_anchor = selected;
	}
	return selected;
}

"""
PROBE = """/*
 * Both starts are the same offset before their anchors. The anchor
 * distance is therefore also the distance between the two starts.
 * Check the actual bytes because ranks and hash buckets can collide.
 */
static forceinline void
hc_probe_anchor(const u8 *input, u64 position, u64 selected, u64 previous,
		u32 seq4, u32 max_len, u32 *best_len, const u8 **best_match)
{
	if (previous == 0 || previous >= selected)
		return;
	u64 distance = selected - previous;
	if (distance >= MATCHFINDER_WINDOW_SIZE || distance > position)
		return;

	const u8 *match = input - distance;
	if (match != *best_match)
		hc_direct_probe(input, match, seq4, max_len, best_len, best_match);
}

"""


def replace_once(text, original, replacement):
    assert text.count(original) == 1, original
    return text.replace(original, replacement, 1)


def guard_section(text, start, end):
    begin = text.index(start)
    finish = text.index(end, begin)
    body = text[begin:finish].rstrip('\n')
    return text[:begin] + '#if HC_KEEP_DENSE\n' + body + '\n#endif\n' + text[finish:]


def transform(text):
    text = replace_once(text, 'struct MATCHFINDER_ALIGNED hc_matchfinder  {',
                        '#define HC_ANCHOR_ORDER 15\n\n' + STATE +
                        'struct MATCHFINDER_ALIGNED hc_matchfinder  {')
    text = guard_section(text, '\tmf_pos_t direct5[', '\n};')
    text = replace_once(text, '#endif\n\n};', '#endif\n' + TABLE + '};')
    text = guard_section(text, 'static forceinline void\nhc_direct_hashes', '/* Every table hit')
    text = replace_once(text, '/* Every table hit', REMEMBER + '/* Every table hit')
    text = replace_once(text, '/* Prepare the matchfinder', PROBE + '/* Prepare the matchfinder')
    text = guard_section(text, '\tmatchfinder_init(mf->direct5', '\n}')
    text = replace_once(text, 'sizeof(mf->direct8));\n#endif\n\n}', 'sizeof(mf->direct8));\n#endif\n'
                        '\tmf->anchor_window_start = 0;\n\tmf->last_anchor = 0;\n'
                        '\tmemset(mf->anchors, 0, sizeof(mf->anchors));\n}')
    text = replace_once(text, 'STATIC_ASSERT(sizeof(*mf) % MATCHFINDER_SIZE_ALIGNMENT == 0);\n\n'
                        '\tmatchfinder_rebase((mf_pos_t *)mf, sizeof(*mf));',
                        'const size_t relative_bytes = offsetof(struct hc_matchfinder, anchor_window_start);\n'
                        '\tSTATIC_ASSERT(offsetof(struct hc_matchfinder, anchor_window_start) %\n'
                        '\t\t      MATCHFINDER_SIZE_ALIGNMENT == 0);\n'
                        '\tmatchfinder_rebase((mf_pos_t *)mf, relative_bytes);\n'
                        '\tmf->anchor_window_start += MATCHFINDER_WINDOW_SIZE;')
    text = guard_section(text, '\tmf_pos_t direct5 = cutoff', '\t/* Compute the next hash codes.  */')
    text = replace_once(text, '\t/* Compute the next hash codes.  */',
                        '\tu64 position = mf->anchor_window_start + cur_pos;\n'
                        '\tu64 selected = max_len >= 11 ? hc_remember_anchor(mf, in_next, position) : 0;\n\n'
                        '\t/* Compute the next hash codes.  */')
    text = replace_once(text, '\tif (cur_node4 <= cutoff && (best_len >= 3 || cur_node3 <= cutoff))\n'
                        '\t\tgoto out;\n', '')
    text = replace_once(text, '\tif (cur_node4 <= cutoff || best_len >= nice_len)\n\t\tgoto out;',
                        '\tif (best_len >= nice_len)\n\t\tgoto out;\n'
                        '\tif (cur_node4 <= cutoff)\n\t\tgoto probe_anchors;')
    text = guard_section(text, '\tif (direct8 > direct5)', 'out:\n')
    text = replace_once(text, 'out:\n\t*offset_ret',
                        'probe_anchors:\n'
                        '\tif (selected != 0 && best_len < nice_len) {\n'
                        '\t\tstruct hc_anchor_history history = mf->last_anchor_candidates;\n'
                        '\t\thc_probe_anchor(in_next, position, selected, history.newest,\n'
                        '\t\t\t\tseq4, max_len, &best_len, &best_matchptr);\n'
                        '\t\tif (best_len < nice_len)\n'
                        '\t\t\thc_probe_anchor(in_next, position, selected, history.previous,\n'
                        '\t\t\t\t\tseq4, max_len, &best_len, &best_matchptr);\n'
                        '\t}\n'
                        'out:\n\t*offset_ret')
    text = guard_section(text, '\t\tif ((cur_pos & (DIRECT_SKIP_STRIDE - 1))',
                         '\t\tnext_hashseq = get_unaligned_le32(++in_next);')
    text = replace_once(text, '\t\tnext_hashseq = get_unaligned_le32(++in_next);',
                        '\t\tif (in_end - in_next >= 11)\n'
                        '\t\t\thc_remember_anchor(mf, in_next, mf->anchor_window_start + cur_pos);\n\n'
                        '\t\tnext_hashseq = get_unaligned_le32(++in_next);')
    return text


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('replace', 'supplement'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    baseline = root / 'shared-history-packets/paired3'
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    out = stage / args.mode
    header_text = transform((baseline / 'lib/hc_matchfinder.h').read_text())
    out.mkdir()
    copytree(baseline / 'lib', out / 'lib')
    for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(baseline / name, out / name)
    (out / 'lib/hc_matchfinder.h').write_text(header_text)

    cc = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
          '-mmacosx-version-min=15.0', '-I', out, f'-DHC_KEEP_DENSE={int(args.mode == "supplement")}']
    run([*cc, '-c', out / 'lib/deflate_compress.c', '-o', out / 'encoder.o'], check=True)
    run([*cc, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o',
         root / 'reference-four-exact/driver.o', reference / 'libdeflate-alloc.o',
         reference / 'libdeflate-arm.o', allocator, '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
