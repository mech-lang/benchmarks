"""Build a checked suffix certificate with the qualified Mech profile."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import run


CERTIFICATE = """// A longer match must have the requested prefix at the same distance as
// the requested suffix. Prove absence only after the live suffix walk ends.
level6-inverse-prefix(input<[u8]>, position<u64>, key<u32>, distance<u64>) => (out<bool>) :=
  out := (distance <= position?
    | true => prefix-readable(input, position - distance) == key
    | false => false).

#WindowInverse(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, at<u64>, first<u64>, distance<u64>) => <bool>
  | :Check(distance<u64>, credits<u64>)
  | :Done(absent<bool>).
#WindowInverse(links, input, position, key, at, first, distance) -> :Check(distance, 3u64)
  :Check(distance, credits)
    | distance >= 32768u64 -> :Done(true)
    | distance == 0u64 || distance > at || credits == 0u64 -> :Done(false)
    | distance >= first && level6-inverse-prefix(input, position, key, distance) -> :Done(false)
    | * -> {
        prior := at - distance
        next := bits/wrapping-add(distance, level6-window-current(links, prior))
      } -> :Check(next, bits/wrapping-sub(credits, 1u64))
  :Done(absent) => absent.

"""


ONE = """// Establish that the suffix chain has only one live occurrence before
// reading any candidate prefix.
level6-inverse-single(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, at<u64>, first<u64>, distance<u64>) => (out<bool>) :=
  prior := at - distance
  next := bits/wrapping-add(distance, level6-window-current(links, prior))
  only := next >= 32768u64
  out := (only? | true => (distance < first || !level6-inverse-prefix(input, position, key, distance)) | false => false).

"""


WINNER = """// A sole suffix candidate within the byte-span bound is within the
// original hash visit budget. Return one remaining visit since no older
// or newer candidate can exceed this search's current floor.
level6-inverse-sole(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, at<u64>, first<u64>, attempts<u64>, distance<u64>) => (out<u64>) :=
  prior := at - distance
  next := bits/wrapping-add(distance, level6-window-current(links, prior))
  only := next >= 32768u64
  viable := (only && distance >= first?
    | true => level6-inverse-prefix(input, position, key, distance)
    | false => false)
  in-budget := distance < position && bits/wrapping-sub(distance, first) < attempts
  out := (!only? | true => 18446744073709551615u64 | false =>
    (!viable? | true => 0u64 | false =>
      (in-budget? | true => level6-reference-found(distance, 1u64) | false => 18446744073709551615u64))).

"""


PACKED_INDEX = """// Keep the latest two positions in each long bucket, and both
// distances in its prepared link. The parser still walks the first links.
level6-window-rebase-offsets(entry<u32>) => (out<u32>) :=
  raw := bt-word32(entry)
  marks := bits/and(raw, 2147516416u64)
  keep := bits/wrapping-sub(marks, bits/shift-right-wrap(marks, 15u64))
  out := bt-narrow32(bits/and(raw, keep)).

"""


def pack_suffix_history(source, once):
    source = source.replace('<[u16]:1,98304>', '<[u32]:1,98304>')
    source = once(source, '[0u16 | i <- 0u64..=98303u64]', '[0u32 | i <- 0u64..=98303u64]')
    source = once(source, '(seed? | true => 32768u16 | false => 0u16)',
                  '(seed? | true => 32768u32 | false => 0u32)')
    source = once(source, "=> rebase-node(head-row)", "=> level6-window-rebase-offsets(head-row)")
    start = source.index('level6-window-index-key(heads<')
    source = source[:start] + PACKED_INDEX + source[start:]
    source = once(source, """  previous4 := bt-word16(heads[head4])
  previous3 := bt-word16(heads[head3])
  ~indexed := heads
  indexed[head4] = bt-narrow16(ordinal)
  indexed[head3] = bt-narrow16(ordinal)
  ~distances := links
  distances[level6-window-slot4(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous4))
  distances[level6-window-slot3(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous3))""",
        """  previous := bt-word32(heads[head4])
  previous4 := bits/and(previous, 65535u64)
  older := bits/shift-right-wrap(previous, 16u64)
  previous3 := bt-word32(heads[head3])
  ~indexed := heads
  indexed[head4] = bt-pack-entry(ordinal, previous4)
  indexed[head3] = bt-narrow32(ordinal)
  ~distances := links
  distances[level6-window-slot4(position)] = bt-pack-entry(bits/wrapping-sub(ordinal, previous4), bits/wrapping-sub(ordinal, older))
  distances[level6-window-slot3(position)] = bt-narrow32(bits/wrapping-sub(ordinal, previous3))""")
    source = once(source, 'bt-word16(links[level6-window-slot4(position)])',
                  'bits/and(bt-word32(links[level6-window-slot4(position)]), 65535u64)')
    return once(source, 'bt-word16(link-row[level6-window-slot3(position)])',
                'bt-word32(link-row[level6-window-slot3(position)])')


def transform(source, mode, once):
    if mode == 'mech-packed-control':
        return source
    if mode == 'mech-packed':
        source = pack_suffix_history(source, once)
    begin = source.index('level6-window-ending(links<')
    stop = source.index('level6-window-search(links<', begin)
    code = source[begin:stop]
    marker = '  early := (at < through? | true => level6-window-current(links, at) >= 32768u64 | false => false)'
    readiness = 'distance != 0u64 && latest != 0u64 && latest < 32768u64 && attempts >= 8u64'
    if mode == 'mech-packed':
        code = once(code, marker, f"""  entry := (at < through? | true => bt-word32(links[level6-window-slot4(at)]) | false => 0u64)
  latest := bits/and(entry, 65535u64)
  second := bits/shift-right-wrap(entry, 16u64)
  ready := {readiness} && second >= 32768u64
  absent := (ready?
    | true => (latest < distance || !level6-inverse-prefix(input, position, key, latest))
    | false => false)
  early := latest >= 32768u64 || absent""")
        certificate = CERTIFICATE[:CERTIFICATE.index('#WindowInverse')]
        return source[:begin] + certificate + code + source[stop:]
    if mode == 'mech-single-winner':
        readiness += ' && latest <= at'
        code = once(code, marker, f"""  latest := (at < through? | true => level6-window-current(links, at) | false => 0u64)
  ready := {readiness}
  known := (ready? | true => level6-inverse-sole(links, input, position, key, at, distance, attempts, latest) | false => 18446744073709551615u64)
  early := latest >= 32768u64""")
        code = once(code, """  out := ((early || available < 4u64)?
    | true => 0u64
    | false => ((at <= available - 4u64)?
      | true => level6-window-suffix(links, input, position, key, at, prefix-readable(input, at), distance, attempts)
      | false => 0u64)).""",
            """  out := (known != 18446744073709551615u64? | true => known | false =>
    ((early || available < 4u64)?
      | true => 0u64
      | false => ((at <= available - 4u64)?
        | true => level6-window-suffix(links, input, position, key, at, prefix-readable(input, at), distance, attempts)
        | false => 0u64))).""")
        certificate = CERTIFICATE[:CERTIFICATE.index('#WindowInverse')] + WINNER
        return source[:begin] + certificate + code + source[stop:]
    if mode == 'mech-selective':
        readiness += ' && latest >= 4096u64 && distance < latest'
    helper = '#WindowInverse'
    certificate = CERTIFICATE
    if mode == 'mech-single':
        readiness += ' && latest <= at'
        helper = 'level6-inverse-single'
        certificate = CERTIFICATE[:CERTIFICATE.index('#WindowInverse')] + ONE
    code = once(code, marker, f"""  latest := (at < through? | true => level6-window-current(links, at) | false => 0u64)
  ready := {readiness}
  absent := (ready? | true => {helper}(links, input, position, key, at, distance, latest) | false => false)
  early := latest >= 32768u64 || absent""")
    return source[:begin] + certificate + code + source[stop:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('mech-inverse', 'mech-selective', 'mech-single', 'mech-single-winner', 'mech-packed', 'mech-packed-control'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / args.mode
    out.mkdir()
    artifact = root / 'window-suffix-monotone/artifact'
    compiler = root / 'monotone-window-compiler'
    driver = compiler / 'emit-monotone'
    if args.mode.startswith('mech-packed'):
        compiler = root / 'packed-rebase-compiler'
        driver = compiler / 'emit-vector'
    library = lab.parent / 'compiler/libraries/mechdeflate'
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    methods = run_path(str(root / 'shared-history-packets/build.py'))
    source = transform((root / 'window-suffix-monotone.mec').read_text(),
                       args.mode, methods['replace_once']).encode()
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
             '--driver', driver],
            cwd=lab, stdout=log, stderr=log, check=True)
    with (out / 'link.log').open('w') as log:
        run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
             'fixture-host.o', 'fixture-mech.a', native / 'program.o', allocator, '-o', out / 'worker'],
            cwd=lab, stdout=log, stderr=log, check=True)
    print(f'Linked {args.mode} at {out / "worker"}', flush=True)


if __name__ == '__main__':
    main()
