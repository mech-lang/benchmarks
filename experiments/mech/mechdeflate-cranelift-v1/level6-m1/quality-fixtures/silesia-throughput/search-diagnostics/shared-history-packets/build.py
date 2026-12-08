"""Build exact C history-packet and coded-bit diagnostics on the pinned host."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile, copytree
from subprocess import run


EPOCH_HELPER = r"""
/* A live anchor belongs to the current or immediately previous epoch. */
static forceinline hc_bucket_t
hc_bucket_read_at(const struct hc_bucket_slots *slots, mf_pos_t anchor)
{
	hc_bucket_t pack = hc_bucket_read(slots);

	if (anchor < 0) {
		const u64 signs = UINT64_C(0x8000800080008000);
		u64 expired = pack & signs;
		u64 expired_low_bits = expired - (expired >> 15);
		pack = (pack & ~expired_low_bits) | signs;
	}
	return pack;
}

"""

BIT_COST = r"""
	/* Count the bits in the block type actually selected by this writer. */
	const struct deflate_codes *selected = best_cost == static_cost ?
		&c->static_codes : &c->codes;
	u32 literals = 0, matches = 0, literal_bits = 0, length_bits = 0;
	u32 distance_bits = 0, distance_extra_bits = 0, length_extra_bits = 0;
	u32 stored = best_cost == uncompressed_cost;

	if (stored) {
		literals = block_length;
		literal_bits = 8 * block_length;
	} else {
		for (unsigned i = 0; i < 256; i++) {
			literals += c->freqs.litlen[i];
			literal_bits += c->freqs.litlen[i] * selected->lens.litlen[i];
		}
		for (unsigned slot = 0; slot < ARRAY_LEN(deflate_extra_length_bits); slot++) {
			unsigned code = slot + DEFLATE_FIRST_LEN_SYM;
			unsigned count = c->freqs.litlen[code];
			matches += count;
			length_extra_bits += count * deflate_extra_length_bits[slot];
			length_bits += count * selected->lens.litlen[code];
		}
		for (unsigned slot = 0; slot < ARRAY_LEN(deflate_extra_offset_bits); slot++) {
			unsigned count = c->freqs.offset[slot];
			distance_extra_bits += count * deflate_extra_offset_bits[slot];
			distance_bits += count * selected->lens.offset[slot];
		}
	}
	u32 header = best_cost - literal_bits - length_bits - length_extra_bits -
		     distance_bits - distance_extra_bits;
	fprintf(stderr, "coded-bits %u %u %u %u %u %u %u %u %u %u %u\n",
		block_length, best_cost, header, literal_bits, length_bits,
		length_extra_bits, distance_bits, distance_extra_bits, literals,
		matches, stored);

"""


def replace_once(text, previous, replacement):
    assert text.count(previous) == 1, previous
    return text.replace(previous, replacement)


def shared_packets(header, grouped, epoch):
    old_rebase = ('\tSTATIC_ASSERT(sizeof(*mf) % MATCHFINDER_SIZE_ALIGNMENT == 0);\n\n'
                  '\tmatchfinder_rebase((mf_pos_t *)mf, sizeof(*mf));')
    if epoch:
        rebase_bytes = 'HC_MATCHFINDER_TOTAL_HASH_SIZE'
    else:
        rebase_bytes = 'offsetof(struct hc_matchfinder, partial_len)'
    header = replace_once(header, old_rebase,
        f'\tSTATIC_ASSERT({rebase_bytes} % MATCHFINDER_SIZE_ALIGNMENT == 0);\n'
        f'\tmatchfinder_rebase((mf_pos_t *)mf, {rebase_bytes});')

    if grouped:
        array = '\tstruct hc_bucket_slots next_tab[MATCHFINDER_WINDOW_SIZE];'
        header = replace_once(header, array, array +
                             '\n\n\t/* Positions in the incomplete group at the hash head. */\n'
                             '\tu8 partial_len[1UL << HC_MATCHFINDER_HASH4_ORDER];')
        init = '\tmatchfinder_init((mf_pos_t *)mf, HC_MATCHFINDER_TOTAL_HASH_SIZE);'
        header = replace_once(header, init, init + '\n\tmemset(mf->partial_len, 0, sizeof(mf->partial_len));')
        save = '\thc_bucket_write(&mf->next_tab[cur_pos], bucket);'
        assert header.count(save) == 2
        probe_start = header.index('hc_matchfinder_longest_match(')
        probe_finish = header.index('hc_matchfinder_skip_bytes(', probe_start)
        first = header[probe_start:probe_finish]
        first = replace_once(first, save,
                             '\tunsigned old_count = mf->partial_len[hash4];\n'
                             '\tunsigned used = old_count % HC_BUCKET_WIDTH;\n'
                             '\tif (used == 0)\n\t\t' + save.lstrip() + '\n'
                             '\tmf->partial_len[hash4] = used + 1;')
        first = replace_once(first, '\tunsigned lanes_left = HC_BUCKET_WIDTH;',
                             '\tunsigned lanes_left = old_count;')
        rest = replace_once(header[probe_finish:], '\t' + save,
                           '\t\tunsigned used = mf->partial_len[hash4] % HC_BUCKET_WIDTH;\n'
                           '\t\tif (used == 0)\n\t\t\t' + save.lstrip() + '\n'
                           '\t\tmf->partial_len[hash4] = used + 1;')
        header = header[:probe_start] + first + rest

    if epoch:
        marker = 'static forceinline void\nhc_bucket_write('
        header = replace_once(header, marker, EPOCH_HELPER + marker)
        read = 'hc_bucket_read(&mf->next_tab[candidate & (MATCHFINDER_WINDOW_SIZE - 1)])'
        assert header.count(read) == 2
        header = header.replace(read,
            'hc_bucket_read_at(&mf->next_tab[candidate & (MATCHFINDER_WINDOW_SIZE - 1)], candidate)')
    return header


def coded_bits(source):
    first = source.index('static void\ndeflate_flush_block(')
    marker = '\tbest_cost = MIN(dynamic_cost, MIN(static_cost, uncompressed_cost));'
    return '#include <stdio.h>\n' + source[:first] + replace_once(
        source[first:], marker, marker + '\n' + BIT_COST)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=(
        'checkpoint', 'epoch', 'checkpoint-epoch',
        'bits-pinned', 'bits-shallow', 'bits-absorbed'))
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / args.mode
    out.mkdir()
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    packed = root / 'reference-four-exact'
    shallow = root / 'direct-prefixes-reference-4-4'
    absorbed = root / 'prefix-length-edges/coalesce-absorb'
    baseline = {'bits-pinned': reference, 'bits-shallow': shallow,
                'bits-absorbed': absorbed}.get(args.mode, packed)
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    copytree(baseline / 'lib', out / 'lib')
    for file in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(baseline / file, out / file)
    source = out / 'lib/deflate_compress.c'
    if args.mode.startswith('bits-'):
        source.write_text(coded_bits(source.read_text()))
    else:
        header = out / 'lib/hc_matchfinder.h'
        header.write_text(shared_packets(header.read_text(), args.mode.startswith('checkpoint'),
                                         args.mode.endswith('epoch')))

    cc = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
          '-mmacosx-version-min=15.0', '-I', out]
    run([*cc, '-c', source, '-o', out / 'encoder.o'], check=True)
    run([*cc, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', packed / 'driver.o',
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
