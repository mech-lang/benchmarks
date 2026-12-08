"""Read live medium-block Huffman symbols directly from the packed tally."""

from pathlib import Path
import re
import sys


origin, destination = map(Path, sys.argv[1:])
source = origin.read_text()
functions = {
    'level6-short-collect-price': 'level6-medium-collect-price',
    'level6-short-canonical-words': 'level6-medium-canonical-words',
    'level6-short-normal-code': 'level6-medium-normal-code',
    'level6-short-degenerate-code': 'level6-medium-degenerate-code',
    'level6-short-sort-and-assign': 'level6-medium-sort-and-assign',
    'level6-short-load-tallies': 'level6-medium-load-tallies',
    'level6-short-pack-tallies': 'level6-medium-pack-tallies',
    'level6-short-make-tallied-code': 'level6-medium-make-tallied-code',
    'level6-small-build-codes': 'level6-medium-build-codes',
    'level6-short-write-compressed': 'level6-medium-write-compressed',
    'level6-short-price-flush': 'level6-medium-price-flush',
}
copies = [re.search(rf'^{name}\([^\n]+\n.+?(?=\n\n)', source,re.M|re.S)[0] for name in functions]
helpers = '\n\n'.join(copies)
for old,new in functions.items():
    helpers = helpers.replace(old+'(',new+'(')
helpers = helpers.replace('[u16]:1,8512', '[u16]:1,75856').replace('8193u64', '75537u64')
helpers = helpers.replace(
    '  out := bits/wrapping-mul(frequency, bits/wrapping-add(weight, width)).',
    '''  fixed := bits/shift-left-wrap(bits/shift-right-wrap(weight, 16u64), 32u64)
  dynamic := bits/wrapping-add(bits/and(weight, 65535u64), width)
  out := bits/wrapping-mul(frequency, bits/or(fixed, dynamic)).''')
helpers = helpers.replace('bits/and(count-price, 65535u64)', 'bits/and(count-price, 4294967295u64)')
helpers = helpers.replace('bits/shift-right-wrap(count-price, 16u64)', 'bits/shift-right-wrap(count-price, 32u64)')
helpers = helpers.replace(
    '  out := level6-write-tokens(header.bytes, header.bitbuf, header.bitcount, input, 0u64, end, 0u64, tokens, words, 0u64, count).',
    '''  out := ((count >= 1024u64)?
    | true => level6-write-coded(header, input, 0u64, end, tokens, words, count)
    | false => level6-write-tokens(header.bytes, header.bitbuf, header.bitcount, input, 0u64, end, 0u64, tokens, words, 0u64, count)).''')
marker = 'level6-compress-medium(input<[u8]>'
original = '''  freqs := [bt-narrow32(bt-word16(parsed.history[bits/wrapping-add(75537u64, i)])) | i <- 0u64..=319u64]
  bytes := sequence/reserve(output, deflate-compress-bound(length))
  fixed := sequence/reserve(deflate-fixed-main-codewords, 0u64)
  stream := level6-flush-adaptive(bytes, 0u64, 0u64, input, 0u64, length, parsed.tokens, freqs, fixed, 1u64)'''
updated = '''  bytes := sequence/reserve(output, deflate-compress-bound(length))
  stream := level6-medium-price-flush(bytes, input, length, parsed.tokens, parsed.history)'''
assert source.count(marker) == source.count(original) == 1
source = source.replace(marker, '// The two 32-bit price lanes cover every bounded medium block.\n'+helpers+'\n\n'+marker)
destination.write_text(source.replace(original, updated))
