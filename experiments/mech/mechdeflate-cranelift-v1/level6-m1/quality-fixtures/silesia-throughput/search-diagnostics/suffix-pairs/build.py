"""Emit exact two-candidate suffix walks with the pinned Mech compiler."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import run


UNROLLED = """#WindowSuffix(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => <u64>
  | :First(distance<u64>, attempts<u64>)
  | :FirstMatch(distance<u64>, attempts<u64>, prior<u64>, next<u64>, ending<u32>)
  | :Second(distance<u64>, attempts<u64>)
  | :SecondMatch(distance<u64>, attempts<u64>, prior<u64>, next<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowSuffix(links, input, position, key, suffix-at, tail-key, distance, attempts) -> :First(distance, attempts)
  :First(distance, attempts)
    | distance >= 32768u64 -> :Done(0u64)
    | distance > suffix-at -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        next := bits/wrapping-add(distance, level6-window-current(links, prior))
        ending := load-prefix(input, bits/wrapping-sub(suffix-at, distance))
      } -> :FirstMatch(distance, attempts, prior, next, ending)
  :FirstMatch(distance, attempts, prior, next, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, attempts))
    | attempts <= 1u64 -> :Done(0u64)
    | * -> :Second(next, attempts)
  :Second(distance, attempts)
    | distance >= 32768u64 -> :Done(0u64)
    | distance > suffix-at -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        next := bits/wrapping-add(distance, level6-window-current(links, prior))
        ending := load-prefix(input, bits/wrapping-sub(suffix-at, distance))
      } -> :SecondMatch(distance, attempts, prior, next, ending)
  :SecondMatch(distance, attempts, prior, next, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, bits/wrapping-sub(attempts, 1u64)))
    | attempts <= 2u64 -> :Done(0u64)
    | * -> :First(next, bits/wrapping-sub(attempts, 2u64))
  :Done(word) => word.

"""

PAIRED = """// The second suffix read has the same window and visit admission as the
// first. Both suffixes can be loaded before either prefix is checked.
#WindowSuffixPair(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, limit<u64>, distance<u64>, attempts<u64>) => <u64>
  | :Read(distance<u64>, attempts<u64>)
  | :Dispatch(distance<u64>, attempts<u64>, prior<u64>, second<u64>)
  | :Pair(distance<u64>, attempts<u64>, prior<u64>, second<u64>, other<u64>, next<u64>, ending<u32>, other-ending<u32>)
  | :Last(distance<u64>, attempts<u64>, prior<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowSuffixPair(links, input, position, key, suffix-at, tail-key, limit, distance, attempts) -> :Read(distance, attempts)
  :Read(distance, attempts)
    | distance > limit -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        second := bits/wrapping-add(distance, level6-window-current(links, prior))
      } -> :Dispatch(distance, attempts, prior, second)
  :Dispatch(distance, attempts, prior, second)
    | attempts > 1u64 && second <= limit -> {
        other := bits/wrapping-sub(position, second)
        ending := load-prefix(input, bits/wrapping-sub(suffix-at, distance))
        other-ending := load-prefix(input, bits/wrapping-sub(suffix-at, second))
        next := bits/wrapping-add(second, level6-window-current(links, other))
      } -> :Pair(distance, attempts, prior, second, other, next, ending, other-ending)
    | * -> {
        ending := load-prefix(input, bits/wrapping-sub(suffix-at, distance))
      } -> :Last(distance, attempts, prior, ending)
  :Pair(distance, attempts, prior, second, other, next, ending, other-ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, attempts))
    | level6-window-compares-prefix(input, other, key, tail-key, other-ending) -> :Done(level6-reference-found(second, bits/wrapping-sub(attempts, 1u64)))
    | attempts <= 2u64 -> :Done(0u64)
    | * -> :Read(next, bits/wrapping-sub(attempts, 2u64))
  :Last(distance, attempts, prior, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, attempts))
    | * -> :Done(0u64)
  :Done(word) => word.

"""


def replace_walk(source, mode):
    start = source.index('#WindowSuffix(links<')
    stop = source.index('level6-window-prefix(links<', start)
    if mode == 'unrolled':
        return source[:start] + UNROLLED + source[stop:]
    source = source[:start] + PAIRED + source[stop:]
    previous = '  out := #WindowSuffix(links, input, position, key, suffix-at, tail-key, first, attempts).'
    assert source.count(previous) == 1
    return source.replace(previous, """  limit := bt-minimum(32767u64, suffix-at)
  out := #WindowSuffixPair(links, input, position, key, suffix-at, tail-key, limit, first, attempts).""")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('unrolled', 'paired'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    library = lab.parent / 'compiler/libraries/mechdeflate'
    artifact = root / 'window-suffix-monotone/artifact'
    compiler = root / 'monotone-window-compiler'
    assemble = run_path(str(library / 'assemble-level6.py'))['assemble']
    host = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = host / 'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    out = stage / args.mode
    out.mkdir()
    source = replace_walk((root / 'window-suffix-monotone.mec').read_text(), args.mode).encode()
    (out / 'fragment.mec').write_bytes(source)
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
