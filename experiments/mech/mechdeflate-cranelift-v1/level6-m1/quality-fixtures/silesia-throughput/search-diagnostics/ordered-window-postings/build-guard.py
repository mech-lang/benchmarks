"""Compile an exact Mech suffix walk with one combined continuation check."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import run


GUARDED_WALK = """// The low field is 65536 plus the rank counted from the oldest
// permitted candidate. Its marker is clear when a gap moves past that
// candidate. The visit field is biased by 63 so its marker clears after
// the last allowed visit. A live low field can subtract any U16 gap
// without borrowing into the visit field.
#WindowGuardedSuffix(links<[u16]:1,98304>, input<[u8]>, prefix-base<u64>, suffix-base<u64>, key<u32>, tail-key<u32>, limit<u64>, first<u64>) => <u64>
  | :Read(state<u64>)
  | :Choose(state<u64>, rank<u64>, prior<u64>, next<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowGuardedSuffix(links, input, prefix-base, suffix-base, key, tail-key, limit, first) -> :Read(first)
  :Read(state)
    | bits/and(state, 8454144u64) != 8454144u64 -> :Done(0u64)
    | * -> {
        rank := bits/and(state, 32767u64)
        prior := bits/wrapping-add(prefix-base, rank)
        at := bits/wrapping-add(suffix-base, rank)
        gap := level6-window-current(links, prior)
        next := bits/wrapping-sub(state, bits/wrapping-add(131072u64, gap))
        ending := load-prefix(input, at)
      } -> :Choose(state, rank, prior, next, ending)
  :Choose(state, rank, prior, next, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> {
        distance := bits/wrapping-sub(limit, rank)
        attempts := bits/wrapping-sub(bits/shift-right-wrap(state, 17u64), 63u64)
      } -> :Done(level6-reference-found(distance, attempts))
    | * -> :Read(next)
  :Done(word) => word.

"""

WRAPPER = """level6-window-suffix(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  limit := bt-minimum(suffix-at, 32767u64)
  live := distance != 0u64 && distance <= limit && attempts != 0u64
  out := (live? | true => level6-window-guarded-suffix(links, input, position, key, suffix-at, tail-key, distance, attempts, limit) | false => 0u64).

level6-window-guarded-suffix(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>, limit<u64>) => (out<u64>) :=
  rank := bits/wrapping-sub(limit, distance)
  credits := bits/shift-left-wrap(bits/wrapping-add(attempts, 63u64), 17u64)
  state := bits/or(credits, bits/or(rank, 65536u64))
  prefix-base := bits/wrapping-sub(position, limit)
  suffix-base := bits/wrapping-sub(suffix-at, limit)
  out := (attempts <= 64u64?
    | true => #WindowGuardedSuffix(links, input, prefix-base, suffix-base, key, tail-key, limit, state)
    | false => #WindowSuffix(links, input, position, key, suffix-at, tail-key, distance, attempts)).

"""


def ascending(walk, wrapper):
    start = walk.index('#WindowGuardedSuffix')
    walk = """// The biased distance starts below 65536. A gap that exceeds the
// window limit marks bit 16 without carrying into the visit count.
// The filled visit count marks bit 23. Test both expiry bits together.
""" + walk[start:]
    walk = walk.replace('bits/and(state, 8454144u64) != 8454144u64',
                        'bits/and(state, 8454144u64) != 0u64')
    walk = walk.replace('rank<u64>', 'progress<u64>')
    walk = walk.replace('rank := bits/and(state, 32767u64)',
                        'progress := bits/and(state, 65535u64)')
    walk = walk.replace('bits/wrapping-add(prefix-base, rank)',
                        'bits/wrapping-sub(prefix-base, progress)')
    walk = walk.replace('bits/wrapping-add(suffix-base, rank)',
                        'bits/wrapping-sub(suffix-base, progress)')
    walk = walk.replace('bits/wrapping-sub(state, bits/wrapping-add(131072u64, gap))',
                        'bits/wrapping-add(state, bits/wrapping-add(131072u64, gap))')
    walk = walk.replace('state, rank,', 'state, progress,')
    walk = walk.replace('distance := bits/wrapping-sub(limit, rank)',
                        'distance := bits/wrapping-sub(progress, limit)')
    walk = walk.replace('bits/wrapping-sub(bits/shift-right-wrap(state, 17u64), 63u64)',
                        'bits/wrapping-sub(64u64, bits/shift-right-wrap(state, 17u64))')
    wrapper = wrapper.replace("""  rank := bits/wrapping-sub(limit, distance)
  credits := bits/shift-left-wrap(bits/wrapping-add(attempts, 63u64), 17u64)
  state := bits/or(credits, bits/or(rank, 65536u64))
  prefix-base := bits/wrapping-sub(position, limit)
  suffix-base := bits/wrapping-sub(suffix-at, limit)""", """  bias := bits/wrapping-sub(65535u64, limit)
  progress := bits/wrapping-add(bias, distance)
  credits := bits/shift-left-wrap(bits/wrapping-sub(64u64, attempts), 17u64)
  state := bits/or(credits, progress)
  prefix-base := bits/wrapping-add(position, bias)
  suffix-base := bits/wrapping-add(suffix-at, bias)""")
    wrapper = wrapper.replace('key, tail-key, limit, state)', 'key, tail-key, bias, state)')
    return walk, wrapper


def transform(source, increasing=False):
    start = source.index('level6-window-suffix(links<')
    stop = source.index('// Moving both sides', start)
    walk, wrapper = ascending(GUARDED_WALK, WRAPPER) if increasing else (GUARDED_WALK, WRAPPER)
    return source[:start] + walk + wrapper + source[stop:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--add', action='store_true')
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / ('mech-guard-add' if args.add else 'mech-guard')
    out.mkdir()
    artifact = root / 'window-suffix-monotone/artifact'
    compiler = root / 'monotone-window-compiler'
    library = lab.parent / 'compiler/libraries/mechdeflate'
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    original = (root / 'window-suffix-monotone.mec').read_text()
    source = transform(original, args.add).encode()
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
    print(out / 'worker', flush=True)


if __name__ == '__main__':
    main()
