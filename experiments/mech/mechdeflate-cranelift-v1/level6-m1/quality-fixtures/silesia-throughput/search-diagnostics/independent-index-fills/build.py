"""Compile the Level 6 short and long history preparation as two loops."""
from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path

ROW = '<[u16]:1,98304>'
SCALAR = '<u64>'


def head_pass(kind):
    width = {'three': 3, 'four': 4}[kind]
    update = f'level6-window-index-{kind}'
    fill = f'level6-window-fill-{kind}'
    group = f'level6-window-group-{kind}'
    return f'''
{update}(heads{ROW}, links{ROW}, position{SCALAR}, key{SCALAR}) => (out<level6-window-rows>) :=
  head := level6-window-head{width}(key)
  ordinal := bits/wrapping-add(32768u64, bits/and(position, 32767u64))
  previous := bt-word16(heads[head])
  ~indexed := heads
  indexed[head] = bt-narrow16(ordinal)
  ~distances := links
  distances[level6-window-slot{width}(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous))
  out := {{heads: indexed, links: distances}}.

{group}(heads{ROW}, links{ROW}, position{SCALAR}, word{SCALAR}) => (out<level6-window-rows>) :=
  a := {update}(heads, links, position, word)
  b := {update}(a.heads, a.links, bits/wrapping-add(position, 1u64), bits/shift-right-wrap(word, 8u64))
  c := {update}(b.heads, b.links, bits/wrapping-add(position, 2u64), bits/shift-right-wrap(word, 16u64))
  out := {update}(c.heads, c.links, bits/wrapping-add(position, 3u64), bits/shift-right-wrap(word, 24u64)).

{fill}(heads{ROW}, links{ROW}, input<[u8]>, position{SCALAR}, stop{SCALAR}) => (out<level6-window-rows>) :=
  left := bits/wrapping-sub(stop, position)
  four := left >= 4u64
  indexed := (four?
    | true => {group}(heads, links, position, word-readable(input, position))
    | false => (left != 0u64?
      | true => {update}(heads, links, position, bt-word32(prefix-readable(input, position)))
      | false => {{heads: heads, links: links}}))
  step := (four? | true => 4u64 | false => 1u64)
  out := (left != 0u64?
    | true => {fill}(indexed.heads, indexed.links, input, bits/wrapping-add(position, step), stop)
    | false => indexed).
'''


def transform(source, mode):
    first = 'three' if mode == 'short-first' else 'four'
    last = 'four' if first == 'three' else 'three'
    start = source.index('level6-window-index-key(')
    stop = source.index('level6-window-prepare(', start)
    fill = f'''
// Short and long predecessors update disjoint ranges in both rows.
level6-window-fill-group(heads{ROW}, links{ROW}, input<[u8]>, position{SCALAR}, stop{SCALAR}) => (out<level6-window-rows>) :=
  first := level6-window-fill-{first}(heads, links, input, position, stop)
  out := level6-window-fill-{last}(first.heads, first.links, input, position, stop).

'''
    return source[:start] + head_pass('three') + head_pass('four') + fill + source[stop:]


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('short-first', 'long-first'))
    args = parser.parse_args()
    p = Path(__file__).resolve().parent
    helper = run_path(str(p / 'compile-variant.py'))['compile_variant']
    helper(p, args.mode, transform)
