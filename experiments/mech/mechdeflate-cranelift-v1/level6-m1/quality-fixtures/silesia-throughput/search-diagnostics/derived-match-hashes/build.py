"""Build two layouts that colocate related matchfinder heads."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


# The two hashes have seven bits in common because the fourth byte affects
# only the top eight bits of the 32-bit hash product.
INTERLEAVED = """level6-window-head4(key<u64>) => (out<u64>) :=
  hashed := level6-medium-hash(key)
  group := bits/and(bits/shift-right-wrap(hashed, 1u64), 127u64)
  column := bits/shift-right-wrap(hashed, 8u64)
  lane := bits/and(hashed, 1u64)
  out := group * 768u64 + column * 3u64 + lane + 2u64.

level6-window-head3(key<u64>) => (out<u64>) :=
  triple := bt-narrow32(bits/and(key, 16777215u64))
  hashed := lz-hash(triple, 15u64)
  group := bits/and(hashed, 127u64)
  column := bits/shift-right-wrap(hashed, 7u64)
  out := group * 768u64 + column * 3u64 + 1u64.

"""


WORD_SEED = """level6-window-zero-heads() => (out<[u64]:1,32768>) :=
  out := [0u64 | i <- 0u64..=32767u64].

level6-seeded-history(seed<bool>) => (out<level6-window-history>) :=
  ~heads := level6-window-zero-heads()
  first := (seed? | true => 2147516416u64 | false => 0u64)
  heads[1u64] = first
  through := (seed? | true => 1u64 | false => 0u64)
  out := {heads: heads, links: level6-window-zero-row(), through: through}.

"""


WORD_INDEX = """// The low halfword holds the three-byte head. The next two hold
// the four-byte heads that share the group and high hash byte.
level6-head-lane(word<u64>, shift<u64>, ordinal<u64>) => (out<u64>) :=
  mask := bits/shift-left-wrap(65535u64, shift)
  out := bits/or(bits/and(word, bits/not(mask)), bits/shift-left-wrap(ordinal, shift)).

level6-write-head(heads<[u64]:1,32768>, index<u64>, word<u64>) => (out<[u64]:1,32768>) :=
  ~indexed := heads
  indexed[index] = word
  out := indexed.

level6-write-head-pair(heads<[u64]:1,32768>, short<u64>, short-word<u64>, long<u64>, long-word<u64>) => (out<[u64]:1,32768>) :=
  ~indexed := heads
  indexed[short] = short-word
  indexed[long] = long-word
  out := indexed.

level6-window-index-key(heads<[u64]:1,32768>, links<[u16]:1,98304>, position<u64>, key<u64>) => (out<level6-window-rows>) :=
  triple := bt-narrow32(bits/and(key, 16777215u64))
  hash3 := lz-hash(triple, 15u64)
  hash4 := level6-medium-hash(key)
  group := bits/shift-left-wrap(bits/and(hash3, 127u64), 8u64)
  head3 := group + bits/shift-right-wrap(hash3, 7u64) + 1u64
  head4 := group + bits/shift-right-wrap(hash4, 8u64) + 1u64
  same := head3 == head4
  record4 := heads[head4]
  record3 := (same? | true => record4 | false => heads[head3])
  ordinal := bits/wrapping-add(32768u64, bits/and(position, 32767u64))
  lane := bits/shift-left-wrap(16u64, bits/and(hash4, 1u64))
  previous4 := bits/and(bits/shift-right-wrap(record4, lane), 65535u64)
  previous3 := bits/and(record3, 65535u64)
  word4 := level6-head-lane(record4, lane, ordinal)
  indexed := (same?
    | true => level6-write-head(heads, head4, level6-head-lane(word4, 0u64, ordinal))
    | false => level6-write-head-pair(heads, head3, level6-head-lane(record3, 0u64, ordinal), head4, word4))
  ~distances := links
  distances[level6-window-slot4(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous4))
  distances[level6-window-slot3(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous3))
  out := {heads: indexed, links: distances}.

level6-rebase-heads(word<u64>) => (out<u64>) :=
  marks := bits/and(word, 9223512776490647552u64)
  keep := bits/wrapping-sub(marks, bits/shift-right-wrap(marks, 15u64))
  out := bits/and(word, keep).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


HASH_FROM_PRODUCT = """  hash4 := level6-medium-hash(key)
  long-column := bits/shift-right-wrap(hash4, 8u64)
  fourth := bits/and(bits/shift-right-wrap(key, 24u64), 255u64)
  delta := bits/wrapping-mul(fourth, 189u64)
  short-column := bits/and(bits/wrapping-sub(long-column, delta), 255u64)
  group := bits/and(bits/shift-right-wrap(hash4, 1u64), 127u64)
"""


LINEAR = """  hash3 := bits/or(bits/shift-left-wrap(short-column, 7u64), group)
  head4 := bits/wrapping-add(1u64, hash4)
  head3 := bits/wrapping-add(65537u64, hash3)"""


SHARED_BASE = """  group-base := bits/wrapping-mul(group, 768u64)
  long-base := bits/wrapping-add(group-base, bits/wrapping-mul(long-column, 3u64))
  short-base := bits/wrapping-add(group-base, bits/wrapping-mul(short-column, 3u64))
  head4 := bits/wrapping-add(long-base, bits/wrapping-add(bits/and(hash4, 1u64), 2u64))
  head3 := bits/wrapping-add(short-base, 1u64)"""


def transform(source, mode):
    first = source.index('level6-window-head4(key<')
    end = source.index('// The long distance ring', first)
    if mode == 'interleaved':
        source = source[:first] + INTERLEAVED + source[end:]
        return once(source, '  heads[65537u64] = first', '  heads[2u64] = first')

    if mode in ('product', 'shared-base'):
        source = source[:first] + source[end:]
        old = '  head4 := level6-window-head4(key)\n  head3 := level6-window-head3(key)'
        computed = HASH_FROM_PRODUCT + (LINEAR if mode == 'product' else SHARED_BASE)
        source = once(source, old, computed)
        if mode == 'shared-base':
            source = once(source, '  heads[65537u64] = first', '  heads[2u64] = first')
        return source

    start = source.index('level6-seeded-history(seed<')
    source = source[:start] + WORD_SEED + source[end:]
    start = source.index('level6-window-index-key(heads<')
    end = source.index('level6-window-index-group(heads<', start)
    source = source[:start] + WORD_INDEX + source[end:]
    source = source.replace('heads<[u16]:1,98304>', 'heads<[u64]:1,32768>')
    source = source.replace('head-row<[u16]:1,98304>', 'head-row<[u64]:1,32768>')
    return once(source, '=> rebase-node(head-row)', '=> level6-rebase-heads(head-row)')


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("interleaved", "shared-word", "product", "shared-base"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    current = json.loads((stage / "starting-qualification.json").read_text())
    control = Path(current["source"])
    driver = Path(current["compiler_driver"])
    settings = Path(current["artifact"]) / "compiler.mcfg"
    out = stage / args.mode
    out.mkdir()
    fragment = out / "fragment.mec"
    fragment.write_text(transform(control.read_text(), args.mode))
    library = lab.parent / "compiler/libraries/mechdeflate"
    assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
    encoder = out / "encoder.mec"
    encoder.write_bytes(assemble((library / "mechdeflate.mec").read_bytes(), fragment.read_bytes())
                        .replace(b"<[u8]>", b"<[u8]:1,_>"))
    copy2(settings, out / "compiler.mcfg")
    with (out / "plan.log").open("w") as log:
        run([lab / "quality-round/row-geometry/plan", encoder, out / "program.mecb"],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    native = out / "native"
    with (out / "emit.log").open("w") as log:
        run(["python3", "-B", driver.parent / "emit.py", out, native, "--driver", driver],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    allocator_home = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = allocator_home / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator,
             "-o", out / "worker"], cwd=lab, stdout=log, stderr=STDOUT, check=True)
    pins = {key: sha256(path.read_bytes()).hexdigest() for key, path in {
        "source": fragment, "source_control": control, "driver": driver, "settings": settings,
        "canonical": out / "program.mecb", "program": native / "program.o", "worker": out / "worker",
        "control": Path(current["worker"]) }.items()}
    (out / "build-pins.json").write_text(json.dumps(pins, indent=2) + "\n")
    print(out / "worker", flush=True)


if __name__ == "__main__":
    main()
