"""Build checked Mech writers that combine the length and distance code lookup."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import run


PAIRS = """// A block's length bits and distance code can share one lookup.
// The extra distance value still comes from this match's distance.
level6-pair-item(lengths<[u32]>, offsets<[u64]>, index<u64>) => (out<u64>) :=
  length := bits/shift-right-wrap(index, 5u64)
  slot := bt-minimum(bits/and(index, 31u64), 29u64)
  len<u64> := lengths[bits/wrapping-add(length, 1u64)]
  off := offsets[bits/wrapping-add(slot, 1u64)]
  len-width := bits/shift-right-wrap(len, 24u64)
  off-width := bits/and(bits/shift-right-wrap(off, 16u64), 255u64)
  off-total := bits/and(bits/shift-right-wrap(off, 24u64), 255u64)
  head := bits/or(bits/and(len, 16777215u64), bits/shift-left-wrap(bits/and(off, 65535u64), len-width))
  extra-at := bits/shift-left-wrap(bits/wrapping-add(len-width, off-width), 35u64)
  total := bits/shift-left-wrap(bits/wrapping-add(len-width, off-total), 41u64)
  base := bits/shift-left-wrap(bits/shift-right-wrap(off, 32u64), 47u64)
  out := bits/or(head, bits/or(extra-at, bits/or(total, base))).

level6-pair-code(pairs<[u64]>, length<u64>, distance<u64>, slot<u64>) => (out<(u64,u64)>) :=
  index := bits/or(bits/shift-left-wrap(length, 5u64), slot)
  word := pairs[bits/wrapping-add(index, 1u64)]
  head := bits/and(word, 34359738367u64)
  extra-at := bits/and(bits/shift-right-wrap(word, 35u64), 63u64)
  width := bits/and(bits/shift-right-wrap(word, 41u64), 63u64)
  base := bits/shift-right-wrap(word, 47u64)
  code := bits/or(head, bits/shift-left-wrap(bits/wrapping-sub(distance, base), extra-at))
  out := (code, width).

"""


def transform(source, all_lengths, once):
    start = source.index('level6-write-coded(header<')
    stop = source.index('level6-write-compressed(bytes<', start)
    writer = source[start:stop]
    slot = 'level6-offset-slot(distance)'
    original = f'level6-match-coded(length, distance, lengths, offsets, {slot})'
    ends = 8287 if all_lengths else 543
    marker = '  offsets := [level6-offset-bits(i, words) | i <- 0u64..=29u64]\n'
    writer = once(writer, marker, marker +
                  f'  pairs := [level6-pair-item(lengths, offsets, i) | i <- 0u64..={ends}u64]\n')
    if all_lengths:
        writer = once(writer, original, f'level6-pair-code(pairs, length, distance, {slot})')
        assert writer.count('words, lengths, offsets, ') == 2
        writer = writer.replace('words, lengths, offsets, ', 'words, pairs, ')
        writer = once(writer, 'words<[u32]>, lengths<[u32]>, offsets<[u64]>,',
                      'words<[u32]>, pairs<[u64]>,')
    else:
        new = (f'((length <= 16u64)?\n'
               f'      | true => level6-pair-code(pairs, length, distance, {slot})\n'
               f'      | false => {original})')
        writer = once(writer, original, new)
        assert writer.count('words, lengths, offsets, ') == 2
        writer = writer.replace('words, lengths, offsets, ', 'words, lengths, offsets, pairs, ')
        writer = once(writer, 'words<[u32]>, lengths<[u32]>, offsets<[u64]>,',
                      'words<[u32]>, lengths<[u32]>, offsets<[u64]>, pairs<[u64]>,')
    return source[:start] + PAIRS + writer + source[stop:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('writer-short', 'writer-full'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / args.mode
    out.mkdir()
    artifact = root / 'window-suffix-monotone/artifact'
    compiler = root / 'monotone-window-compiler'
    library = lab.parent / 'compiler/libraries/mechdeflate'
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    methods = run_path(str(stage / 'build.py'))
    source = transform((root / 'window-suffix-monotone.mec').read_text(),
                       args.mode == 'writer-full', methods['replace_once']).encode()
    (out / 'fragment.mec').write_bytes(source)
    assemble = run_path(str(library / 'assemble-level6.py'))['assemble']
    encoder = out / 'encoder.mec'
    encoder.write_bytes(assemble((library / 'mechdeflate.mec').read_bytes(), source)
                        .replace(b'<[u8]>', b'<[u8]:1,_>'))
    copy2(artifact / 'compiler.mcfg', out / 'compiler.mcfg')
    with (out / 'plan.log').open('w') as log:
        run([lab / 'quality-round/row-geometry/plan', encoder, out / 'program.mecb'],
            cwd=lab, stdout=log, stderr=log, check=True)
    native = out / 'native'
    with (out / 'emit.log').open('w') as log:
        run(['python3', '-B', compiler / 'emit.py', out, native,
             '--driver', compiler / 'emit-monotone'],
            cwd=lab, stdout=log, stderr=log, check=True)
    with (out / 'link.log').open('w') as log:
        run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
             'fixture-host.o', 'fixture-mech.a', native / 'program.o', allocator, '-o', out / 'worker'],
            cwd=lab, stdout=log, stderr=log, check=True)
    print(f'Linked {args.mode} at {out / "worker"}', flush=True)


if __name__ == '__main__':
    main()
