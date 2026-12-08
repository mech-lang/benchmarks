"""Admit the full relative predecessor window before reading its words."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


READ = """// A live node is U16. A probe stops when the best match reaches 65,
// so a suffix tested for improvement is at most 61 bytes from the node.
level6-bounded-prefix(input<[u8]>, base<u64>, node<u64>, tail<u64>) => (out<u32>) :=
  slot := bits/wrapping-add(bits/and(node, 65535u64), bits/and(tail, 63u64))
  out := prefix-readable(input, bits/wrapping-add(base, slot)).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index('level6-reference-find-prefix(history<')
    stop = source.index('level6-reference-chain(history<', start)
    checks = source[start:stop].replace('level6-reference-find-', 'level6-bounded-find-')
    checks = once(checks, 'tail-base<u64>, cutoff<u64>', 'tail<u64>, cutoff<u64>')
    checks = once(checks, 'history, input, base, tail-base, cutoff,', 'history, input, base, tail, cutoff,')
    checks = once(checks, 'level6-reference-equal-word(input, bits/wrapping-add(tail-base, node), tail-key)',
                  'level6-bounded-prefix(input, base, node, tail) == tail-key')
    expression = 'level6-reference-equal-word(input, bits/wrapping-add(base, node), key)'
    assert checks.count(expression) == 2
    checks = checks.replace(expression, 'level6-bounded-prefix(input, base, node, 0u64) == key')
    entry = '(out<u64>) :=\n'
    assert checks.count(entry) == 2
    checks = checks.replace(entry, entry + '''  end := base + 65608u64
  window! := end <= sequence/length(input)
''')
    source = source[:stop] + READ + checks + source[stop:]
    source = once(source, '''  candidate := (visit?
    | true => (has-tail?
      | true => level6-reference-find-suffix(history, input, base, tail-base, cutoff, key, tail-key, node, attempts)
      | false => level6-reference-find-prefix(history, input, base, cutoff, key, node, attempts))
    | false => 0u64)''',
                  '''  available := sequence/length(input)
  interior := position >= 32768u64 && available >= 65608u64 && base <= bits/wrapping-sub(available, 65608u64)
  candidate := (visit?
    | true => (interior?
      | true => (has-tail?
        | true => level6-bounded-find-suffix(history, input, base, tail-at, cutoff, key, tail-key, node, attempts)
        | false => level6-bounded-find-prefix(history, input, base, cutoff, key, node, attempts))
      | false => (has-tail?
        | true => level6-reference-find-suffix(history, input, base, tail-base, cutoff, key, tail-key, node, attempts)
        | false => level6-reference-find-prefix(history, input, base, cutoff, key, node, attempts)))
    | false => 0u64)''')
    args.destination.write_text(source)


if __name__ == '__main__':
    main()
