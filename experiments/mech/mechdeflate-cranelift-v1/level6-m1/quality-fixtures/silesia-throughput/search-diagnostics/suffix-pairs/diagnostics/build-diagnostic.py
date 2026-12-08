"""Build a C comparator that carries capped prefix lengths on history links."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile, copytree
from subprocess import run


PREFIX_SUPPORT = r"""
#define HC_PREFIX_BYTES 8

static forceinline u32
hc_prefix_bytes(u64 query, const u8 *candidate)
{
	u64 mismatch = query ^ get_unaligned_le64(candidate);
	return mismatch ? bsf64(mismatch) / 8 : HC_PREFIX_BYTES;
}

"""

SEARCH = r"""
prefix_search: {
	u64 query = get_unaligned_le64(in_next);
	u32 shared = HC_PREFIX_BYTES;
	u32 previous = mf->next_tab[cur_pos];

	for (;;) {
		u32 edge = previous >> 16;
		matchptr = &in_base[cur_node4];
		if (!edge || (edge - 1 == shared && shared < HC_PREFIX_BYTES))
			shared = hc_prefix_bytes(query, matchptr);
		else
			shared = MIN(shared, edge - 1);

		if (shared >= 4 &&
		    (shared > best_len ||
		     (shared == HC_PREFIX_BYTES && best_len >= HC_PREFIX_BYTES &&
		      load_u32_unaligned(matchptr + best_len - 3) ==
		      load_u32_unaligned(in_next + best_len - 3)))) {
			len = shared == HC_PREFIX_BYTES ?
				lz_extend(in_next, matchptr, shared, max_len) : shared;
			if (len > best_len) {
				best_len = len;
				best_matchptr = matchptr;
				if (best_len >= nice_len)
					goto out;
			}
		}

		previous = mf->next_tab[cur_node4 & (MATCHFINDER_WINDOW_SIZE - 1)];
		cur_node4 -= (u16)previous;
		if (cur_node4 <= cutoff || !--depth_remaining)
			goto out;
#if HC_SHORT_PREFIX_ONLY
		if (best_len >= HC_PREFIX_BYTES)
			goto suffix_search;
#endif
	}
}
"""


def replace_once(text, previous, replacement):
    assert text.count(previous) == 1, previous
    return text.replace(previous, replacement)


def matchfinder(text, mode):
    """Store relative distances. Encode a known prefix of 0 to 8 as 1 to 9."""
    text = replace_once(text, 'mf_pos_t next_tab[MATCHFINDER_WINDOW_SIZE];',
                        'u32 next_tab[MATCHFINDER_WINDOW_SIZE];')
    text = replace_once(text, 'matchfinder_rebase((mf_pos_t *)mf, sizeof(*mf));',
                        'matchfinder_rebase((mf_pos_t *)mf, HC_MATCHFINDER_TOTAL_HASH_SIZE);')
    text = replace_once(text, 'mf_pos_t cur_node3, cur_node4;',
                        'mf_pos_t cur_node3;\n\ts32 cur_node4;')
    query_metadata = ''
    skip_metadata = ''
    if mode != 'distance':
        text = replace_once(text, '#define HC_MATCHFINDER_HASH3_ORDER\t15',
                            PREFIX_SUPPORT + '#define HC_MATCHFINDER_HASH3_ORDER\t15')
        query_metadata = r"""
	if (max_len >= HC_PREFIX_BYTES && cur_node4 > cutoff) {
		u32 prefix = hc_prefix_bytes(get_unaligned_le64(in_next),
					     &in_base[cur_node4]);
		mf->next_tab[cur_pos] |= (prefix + 1) << 16;
	}
"""
        skip_metadata = r"""
		if (in_end - in_next >= HC_PREFIX_BYTES &&
		    node > (s32)cur_pos - (s32)MATCHFINDER_WINDOW_SIZE) {
			u32 prefix = hc_prefix_bytes(get_unaligned_le64(in_next),
						     &(*in_base_p)[node]);
			mf->next_tab[cur_pos] |= (prefix + 1) << 16;
		}
"""
    text = replace_once(text, '\tmf->next_tab[cur_pos] = cur_node4;',
                        '\tmf->next_tab[cur_pos] = MIN(cur_pos - cur_node4, MATCHFINDER_WINDOW_SIZE);'
                        + query_metadata)
    text = replace_once(text, '\t\tmf->next_tab[cur_pos] = mf->hash4_tab[hash4];',
                        '\t\ts32 node = mf->hash4_tab[hash4];\n'
                        '\t\tmf->next_tab[cur_pos] = MIN(cur_pos - node, MATCHFINDER_WINDOW_SIZE);'
                        + skip_metadata)
    old_next = 'cur_node4 = mf->next_tab[cur_node4 & (MATCHFINDER_WINDOW_SIZE - 1)];'
    assert text.count(old_next) == 4
    text = text.replace(old_next,
                        'cur_node4 -= (u16)mf->next_tab[cur_node4 & (MATCHFINDER_WINDOW_SIZE - 1)];')

    if mode != 'distance':
        first_match = '\t\t/* Check for a length 4 match.  */'
        text = replace_once(text, first_match, '''
		if (max_len >= HC_PREFIX_BYTES && cur_node4 > cutoff)
			goto prefix_search;

''' + first_match)
        initial_floor = '''
	} else {
		if (cur_node4 <= cutoff || best_len >= nice_len)
			goto out;
	}

	/* Check for matches of length >= 5.  */
'''
        added = '''
		if (max_len >= HC_PREFIX_BYTES &&
		    (!HC_SHORT_PREFIX_ONLY || best_len < HC_PREFIX_BYTES))
			goto prefix_search;
'''
        text = replace_once(text, initial_floor, initial_floor.replace(
            '\n\t}\n', added + '\t}\n') +
            ('suffix_search:\n' if mode == 'short' else ''))
        text = replace_once(text, '\nout:\n\t*offset_ret', '\n' + SEARCH + 'out:\n\t*offset_ret')
    return text


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('distance', 'prefix', 'short'))
    options = cli.parse_args()
    package = Path(__file__).resolve().parent
    lab = package.parent.parent
    stage = package / options.mode
    stage.mkdir()
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    frozen = package.parent / 'reference-four-exact'
    host = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = host / 'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    copytree(reference / 'lib', stage / 'lib')
    for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(reference / name, stage / name)
    header = stage / 'lib/hc_matchfinder.h'
    header.write_text(matchfinder(header.read_text(), options.mode))

    compiler = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11',
                '-DNDEBUG', '-mmacosx-version-min=15.0', '-I', stage]
    run([*compiler, f'-DHC_SHORT_PREFIX_ONLY={int(options.mode == "short")}',
         '-c', stage / 'lib/deflate_compress.c', '-o', stage / 'encoder.o'], check=True)
    run([*compiler, '-Wl,-dead_strip', lab / 'fixture-host.o', stage / 'encoder.o',
         frozen / 'driver.o', reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o',
         allocator, '-o', stage / 'worker'], check=True)


if __name__ == '__main__':
    main()
