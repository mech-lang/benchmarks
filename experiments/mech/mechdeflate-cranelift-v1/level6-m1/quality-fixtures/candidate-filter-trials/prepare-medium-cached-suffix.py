"""Carry an exact short suffix with each existing predecessor link."""

from argparse import ArgumentParser
from pathlib import Path
import re


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def cache_for_probe(source, width, tag_bits):
    cell = 16 if tag_bits else 32
    suffix_bits = tag_bits or 8 * width
    ordinal_bits = 14 if tag_bits else 16
    source = once(source, 'position<u64>, head<u16>)', f'position<u64>, word<u64>, head<u{cell}>)')
    source = once(source, 'updated[bucket] = bt-narrow16(ordinal)', f'''suffix := bits/and(bits/shift-right-wrap(word, {32-ordinal_bits}u64), {((1 << suffix_bits)-1) << ordinal_bits}u64)
  ~updated := history
  updated[bucket] = bt-narrow{cell}(bits/or(suffix, ordinal))''')
    source = once(source, '  ~updated := history\n  suffix :=', '  suffix :=')
    source = once(source, 'position<u64>, key<u32>)', 'position<u64>, word<u64>)')
    source = once(source, 'lz-hash(key, 16u64)', 'lz-hash(bt-narrow32(word), 16u64)')
    source = once(source, 'position, history[bucket])', 'position, word, history[bucket])')
    ready = 'level6-medium-suffix-readable(input<[u8]>, position<u64>) => (out<u64>) :=\n'
    ready += '  prefix := bt-word32(prefix-readable(input, position))\n'
    ready += '  first := bits/shift-left-wrap(byte-readable(input, bits/wrapping-add(position, 4u64)), 32u64)\n'
    if width == 2:
        ready += '''  more := sequence/length(input) - position >= 6u64
  second := (more? | true => bits/shift-left-wrap(byte-readable(input, bits/wrapping-add(position, 5u64)), 40u64) | false => 0u64)
  out := bits/or(bits/or(prefix, first), second).

'''
    else:
        ready += '  out := bits/or(prefix, first).\n\n'
    marker = 'level6-medium-index-four(history<'
    source = once(source, marker, ready + marker)
    for shift in (8, 16, 24):
        source = once(source, f'bt-narrow32(bits/shift-right-wrap(word, {shift}u64))',
                      f'bits/shift-right-wrap(word, {shift}u64)')
    source = once(source, 'index-word(history, position, bt-narrow32(word))', 'index-word(history, position, word)')
    if width == 2:
        source = once(source, '''  third := level6-medium-index-word(second, position + 2u64, bits/shift-right-wrap(word, 16u64))
  out := level6-medium-index-word(third, position + 3u64, bits/shift-right-wrap(word, 24u64)).''',
                      '''  out := level6-medium-index-word(second, position + 2u64, bits/shift-right-wrap(word, 16u64)).''')
        source = source.replace('level6-medium-index-four', 'level6-medium-index-three')
        source = source.replace('stop - position >= 4u64', 'stop - position >= 3u64')
        source = source.replace('position + (four? | true => 4u64 | false => 1u64)', 'position + (four? | true => 3u64 | false => 1u64)')
    source = once(source, 'position, prefix-readable(input, position))',
                  'position, level6-medium-suffix-readable(input, position))')
    source = once(source, '  node := bt-word16(head)',
                  f'  entry := bt-word{cell}(head)\n  node := bits/and(entry, {(1 << ordinal_bits)-1}u64)')
    source = once(source, 'maximum >= 8u64? | true => word-readable(input, position) | false => bt-word32(prefix-readable(input, position)))',
                  'maximum >= 8u64? | true => word-readable(input, position) | false => level6-medium-suffix-readable(input, position))')
    source = once(source, 'level6-medium-walk(history, input, position, query, maximum, nice, node, attempts, floor',
                  'level6-medium-walk(history, input, position, bt-word32(bt-narrow32(query)), maximum, nice, node, attempts, floor')
    source = once(source, 'level6-medium-insert(history, bucket, position, head)',
                  'level6-medium-insert(history, bucket, position, query, head)')
    if cell == 32:
        source = once(source, '  count := bt-word16(history[slot])', '  count := bt-word32(history[slot])')
        source = once(source, 'updated[slot] = bt-narrow16', 'updated[slot] = bt-narrow32')
        source = once(source, '0u16 | i <- 0u64..=75855u64', '0u32 | i <- 0u64..=75855u64')
        source, count = re.subn(r'bt-word16\((heads\[[^\]]+\])\)', r'bt-word32(\1)', source)
        assert count == 4
    return source


def cache_for_walk(source, width, tag_bits):
    cell = 16 if tag_bits else 32
    ordinal_bits = 14 if tag_bits else 16
    node_mask = (1 << ordinal_bits)-1
    cut = source.index('level6-medium-eligible-prefix(history<')
    end = source.index('level6-medium-probe-position(history<', cut)
    pre, walk, post = source[:cut], source[cut:end], source[end:]
    link = 'bt-word16(history[bits/wrapping-add(65536u64, node)])'
    pre = once(pre, link, f'bits/and(bt-word{cell}(history[bits/wrapping-add(65536u64, node)]), {node_mask}u64)')
    walk = walk.replace(link, f'bt-word{cell}(history[bits/wrapping-add(65536u64, node)])')
    walk = walk.replace('bt-word16(history[bits/wrapping-add(65536u64, ordinal)])',
                        f'bt-word{cell}(history[bits/wrapping-add(65536u64, ordinal)])')
    for func in ('eligible-prefix','eligible-ending','wide-candidate','wide-walk'):
        pattern = rf'(level6-medium-{func}\([^\n]+), node<u64>, attempts<u64>'
        walk, count = re.subn(pattern,r'\1, entry<u64>, attempts<u64>',walk)
        assert count==1,func
    walk = once(walk,'''  prior := bits/wrapping-sub(node, 1u64)
  difference := bits/xor(query, word-readable(input, prior))
  matched := bits/and(difference, required) == 0u64''',
                '''  node := bits/and(entry, @NODE_MASK@u64)
  prior := bits/wrapping-sub(node, 1u64)
  suffix := bits/xor(bits/shift-right-wrap(entry, @ORDINAL@u64), bits/shift-right-wrap(query, 32u64))
  mask := bits/and(bits/shift-right-wrap(required, 32u64), @MASK@u64)
  possible := bits/and(suffix, mask) == 0u64
  difference := (possible? | true => bits/xor(query, word-readable(input, prior)) | false => 0u64)
  matched := possible && bits/and(difference, required) == 0u64''')
    walk = once(walk,'''  prior := bits/wrapping-sub(node, 1u64)
  near := prefix-readable(input, bits/wrapping-add(prior, tail)) == ending''',
                '''  node := bits/and(entry, @NODE_MASK@u64)
  prior := bits/wrapping-sub(node, 1u64)
  needed := bits/and(bits/shift-right-wrap(query, 32u64), @MASK@u64)
  possible := bits/shift-right-wrap(entry, @ORDINAL@u64) == needed
  near := (possible? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)''')
    walk = once(walk, 'query, required, node, attempts)', 'query, required, entry, attempts)')
    walk = once(walk, 'prefix-readable(input, position + tail), node, attempts)',
                'prefix-readable(input, position + tail), entry, attempts)')
    walk = once(walk, '  visiting := node != 0u64 && best < nice', '  visiting := entry != 0u64 && best < nice')
    walk = once(walk, 'position, query, node, attempts, best)', 'position, query, entry, attempts, best)')
    post = once(post, 'query, maximum, nice, node, attempts, floor, 0u64)',
                'query, maximum, nice, entry, attempts, floor, 0u64)')
    suffix_mask = (1 << (tag_bits or 8*width))-1
    walk = walk.replace('@MASK@',str(suffix_mask)).replace('@NODE_MASK@',str(node_mask))
    return pre + walk.replace('@ORDINAL@',str(ordinal_bits)) + post


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--width',type=int,choices=(1,2),required=True)
    cli.add_argument('--tag-bits',type=int,choices=(2,),default=0)
    args=cli.parse_args()
    source=args.origin.read_text()
    cut=source.index('// One contiguous input below 10,000 bytes')
    if args.tag_bits and args.width != 1:
        cli.error('A two-bit tag uses the fifth byte only.')
    medium=source[cut:]
    if not args.tag_bits:
        medium=medium.replace('[u16]:1,75856','[u32]:1,75856')
    medium=cache_for_probe(medium,args.width,args.tag_bits)
    medium=cache_for_walk(medium,args.width,args.tag_bits)
    args.destination.write_text(source[:cut]+medium)


if __name__=='__main__':
    main()
