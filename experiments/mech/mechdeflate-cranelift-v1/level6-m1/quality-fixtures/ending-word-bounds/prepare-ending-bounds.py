"""Use the existing match index to exclude impossible older predecessors."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


PROJECTION = """// If a match improves the floor, its four-byte ending word agrees.
// For a candidate farther away than the ending offset, that word starts
// before this probe and has already been indexed. The latest indexed
// occurrence bounds every such candidate, including hash collisions.
level6-medium-ending-head(history<[u16]:1,75856>, key<u32>) => (out<u64>) :=
  bucket := bits/wrapping-add(lz-hash(key, 16u64), 1u64)
  out := bt-word16(history[bucket]).

"""


SKIP_LEADING = """// Skip the consecutive entries too recent to lie below the ending bound.
// Keep the original chain budget and resume the ordinary comparison loop.
@SKIP@(history<@ROW@>, node<u64>, older<u64>, attempts<u64>) => (out<u64>) :=
  discard := node > older && attempts > 1u64
  next := (discard? | true => bt-word16(history[@LINK@]) | false => 0u64)
  out := (discard?
    | true => @SKIP@(history, next, older, bits/wrapping-sub(attempts, 1u64))
    | false => ((node <= older)? | true => level6-reference-found(node, attempts) | false => 0u64)).

"""

LEADING = """  skip := node <= near && node > older && older > cutoff
  selected := (skip?
    | true => @SKIP@(history, node, older, attempts)
    | false => level6-reference-found(node, attempts))
  first := bits/and(selected, 65535u64)
  remaining := bits/shift-right-wrap(selected, 16u64)
"""


def medium(source, mode):
    first = source.index('level6-medium-eligible-prefix(history<')
    end = source.index('level6-medium-wide-walk(history<', first)
    scans = source[first:end]
    for name in ('prefix', 'ending'):
        start = scans.index(f'level6-medium-eligible-{name}(history<')
        stop = scans.index('\n\n', start)
        scan = scans[start:stop]
        if mode != 'gap':
            scan = once(scan, ', node<u64>, attempts<u64>', ', cutoff<u64>, node<u64>, attempts<u64>')
            scan = once(scan, '| false => (next != 0u64?', '| false => (next > cutoff?')
            scan = once(scan, 'next, attempts - 1u64)', 'cutoff, next, bits/wrapping-sub(attempts, 1u64))')
        else:
            scan = once(scan, ', node<u64>, attempts<u64>',
                        ', near<u64>, older<u64>, cutoff<u64>, node<u64>, attempts<u64>')
            scan = once(scan, '  prior := bits/wrapping-sub(node, 1u64)',
                        '''  prior := bits/wrapping-sub(node, 1u64)
  readable := node > near || node <= older''')
            if name == 'prefix':
                scan = once(scan, '  difference := bits/xor(query, word-readable(input, prior))',
                            '''  difference := (readable? | true => bits/xor(query, word-readable(input, prior)) | false => 0u64)''')
                scan = once(scan, '  matched := bits/and(difference, required) == 0u64',
                            '  matched := readable && bits/and(difference, required) == 0u64')
            else:
                scan = once(scan, '  near := prefix-readable(input, bits/wrapping-add(prior, tail)) == ending',
                            '''  tail-equal := (readable?
    | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending
    | false => false)''')
                scan = once(scan, '  matched := (near?', '  matched := (tail-equal?')
            scan = once(scan, '| false => (next != 0u64?', '| false => (next > cutoff?')
            scan = once(scan, 'next, attempts - 1u64)', 'near, older, cutoff, next, bits/wrapping-sub(attempts, 1u64))')
        scans = scans[:start] + scan + scans[stop:]
    start = scans.index('level6-medium-wide-candidate(history<')
    head, candidate = scans[:start], scans[start:]
    candidate = once(candidate, '''  tail := bits/wrapping-sub(best, 3u64)
  out := (longer?
    | true => level6-medium-eligible-ending(history, input, query, tail, prefix-readable(input, position + tail), node, attempts)
    | false => level6-medium-eligible-prefix(history, input, query, required, node, attempts)).''',
        '''  tail := bt-saturating-sub(best, 3u64)
  ending := (longer?
    | true => prefix-readable(input, bits/wrapping-add(position, tail))
    | false => bt-narrow32(bits/shift-right-wrap(query, bits/shift-left-wrap(tail, 3u64))))
  near := bt-saturating-sub(position, tail)
  projected := (tail != 0u64? | true => level6-medium-ending-head(history, ending) | false => position)
  older := bt-saturating-sub(projected, tail)
  cutoff := (older == 0u64? | true => near | false => 0u64)
  out := (node > cutoff?
    | true => (longer?
      | true => level6-medium-eligible-ending(history, input, query, tail, ending, @BOUNDS@node, attempts)
      | false => level6-medium-eligible-prefix(history, input, query, required, @BOUNDS@node, attempts))
    | false => 0u64).''')
    parameters = 'near, older, cutoff, ' if mode == 'gap' else 'cutoff, '
    helpers = PROJECTION
    if mode == 'leading':
        name = 'level6-medium-skip-leading'
        helpers += SKIP_LEADING.replace('@SKIP@', name).replace('@ROW@', '[u16]:1,75856').replace(
            '@LINK@', 'bits/wrapping-add(65536u64, node)'
        )
        candidate = once(candidate, '  out := (node > cutoff?',
                         LEADING.replace('@SKIP@', name) + '  out := (first > cutoff?')
        assert candidate.count('@BOUNDS@node, attempts') == 2
        candidate = candidate.replace('@BOUNDS@node, attempts', '@BOUNDS@first, remaining')
    return source[:first] + helpers + head + candidate.replace('@BOUNDS@', parameters) + source[end:]


WINDOW = """// A distant candidate can improve the floor only if its ending word
// is already in the same dictionary window. An overlapping candidate
// may still improve it without that earlier ending-word entry.
level6-reference-ending-candidate(history<[u16]:1,98304>, input<[u8]>, current<u64>, base<u64>, tail-base<u64>, cutoff<u64>, tail<u64>, key<u32>, tail-key<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  bucket := bits/wrapping-add(lz-hash(tail-key, 16u64), 1u64)
  recent := bt-word16(history[bucket])
  near := bits/wrapping-sub(bits/wrapping-sub(current, tail), 1u64)
  older := bt-saturating-sub(recent, tail)
  end-cutoff := (older <= cutoff? | true => near | false => cutoff)
  out := (node > end-cutoff?
    | true => level6-reference-find-suffix(history, input, base, tail-base, end-cutoff, key, tail-key, @BOUNDS@node, attempts)
    | false => 0u64).

"""


def window(source, mode):
    start = source.index('level6-reference-find-suffix(history<')
    end = source.index('level6-reference-chain(history<', start)
    suffix = source[start:end]
    if mode == 'gap':
        suffix = once(suffix, ', tail-key<u32>, node<u64>, attempts<u64>',
                      ', tail-key<u32>, near<u64>, older<u64>, node<u64>, attempts<u64>')
        suffix = once(suffix, '  ending := level6-reference-equal-word(input, bits/wrapping-add(tail-base, node), tail-key)',
                      '''  readable := node > near || node <= older
  ending := (readable?
    | true => level6-reference-equal-word(input, bits/wrapping-add(tail-base, node), tail-key)
    | false => false)''')
        suffix = once(suffix, 'key, tail-key, next, attempts - 1u64)',
                      'key, tail-key, near, older, next, bits/wrapping-sub(attempts, 1u64))')
    bounds = 'near, older, ' if mode == 'gap' else ''
    helper = WINDOW.replace('@BOUNDS@', bounds)
    if mode == 'leading':
        name = 'level6-reference-skip-leading'
        lead = LEADING.replace('@SKIP@', name).replace('older > cutoff', 'older > end-cutoff')
        helper = once(helper, '  out := (node > end-cutoff?', lead + '  out := (first > end-cutoff?')
        helper = once(helper, 'key, tail-key, node, attempts)', 'key, tail-key, first, remaining)')
        helper = SKIP_LEADING.replace('@SKIP@', name).replace('@ROW@', '[u16]:1,98304').replace(
            '@LINK@', 'bits/wrapping-add(level6-chain-slot(node), 1u64)'
        ) + helper
    source = source[:start] + suffix + helper + source[end:]
    return once(source, '| true => level6-reference-find-suffix(history, input, base, tail-base, cutoff, key, tail-key, node, attempts)',
                '| true => level6-reference-ending-candidate(history, input, current, base, tail-base, cutoff, tail-at, key, tail-key, node, attempts)')


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('mode', choices=('absence', 'gap', 'leading'))
    cli.add_argument('--scope', choices=('medium', 'window', 'both'), default='medium')
    args = cli.parse_args()
    source = args.origin.read_text()
    if args.scope in ('medium', 'both'):
        source = medium(source, args.mode)
    if args.scope in ('window', 'both'):
        source = window(source, args.mode)
    args.destination.write_text(source)


if __name__ == '__main__':
    main()
