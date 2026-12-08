"""Carry the following fill group’s hash keys through the loop."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


HEADS = """level6-window-long-key(word<u64>) => (out<u64>) :=
  product := bits/wrapping-mul(word, 506832829u64)
  out := bits/shift-right-wrap(bits/and(product, 4294967295u64), 16u64).

level6-window-short-key(word<u64>) => (out<u64>) :=
  triplet := bits/and(word, 16777215u64)
  product := bits/wrapping-mul(triplet, 506832829u64)
  out := bits/shift-right-wrap(bits/and(product, 4294967295u64), 17u64).

"""


INDEX = """level6-window-index-key(heads<[u16]:1,98304>, links<[u16]:1,98304>, position<u64>, key<u64>) => (out<level6-window-rows>) :=
  out := level6-window-index-known(heads, links, position, level6-window-long-key(key), level6-window-short-key(key)).

"""


FILL = """// A four-position fill loads eight bytes. Its high four bytes
// already form the first key of the following group.
level6-window-fill-group(heads<[u16]:1,98304>, links<[u16]:1,98304>, input<[u8]>, position<u64>, stop<u64>, long-key<u64>, short-key<u64>) => (out<level6-window-rows>) :=
  left := bits/wrapping-sub(stop, position)
  four := left >= 4u64
  word := (four? | true => word-readable(input, position) | false => 0u64)
  indexed := (four?
    | true => level6-window-index-group(heads, links, position, word, long-key, short-key)
    | false => (left != 0u64?
      | true => level6-window-index-key(heads, links, position, bt-word32(prefix-readable(input, position)))
      | false => {heads: heads, links: links}))
  step := (four? | true => 4u64 | false => 1u64)
  next-word := bits/shift-right-wrap(word, 32u64)
  out := (left != 0u64?
    | true => level6-window-fill-group(indexed.heads, indexed.links, input, bits/wrapping-add(position, step), stop, level6-window-long-key(next-word), level6-window-short-key(next-word))
    | false => indexed).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def transform(source):
    start = source.index("level6-window-head4(key<")
    stop = source.index("// The long distance ring", start)
    source = source[:start] + HEADS + source[stop:]
    start = source.index("level6-window-index-key(heads<")
    stop = source.index("level6-window-index-group(heads<", start)
    known = source[start:stop]
    known = once(known, "level6-window-index-key(", "level6-window-index-known(")
    known = once(known, "position<u64>, key<u64>", "position<u64>, long-key<u64>, short-key<u64>")
    known = once(known, "  head4 := level6-window-head4(key)", "  head4 := bits/wrapping-add(1u64, bits/and(long-key, 65535u64))")
    known = once(known, "  head3 := level6-window-head3(key)", "  head3 := bits/wrapping-add(65537u64, bits/and(short-key, 32767u64))")
    source = source[:start] + known + INDEX + source[stop:]
    start = source.index("level6-window-index-group(heads<")
    stop = source.index("level6-window-fill-group(heads<", start)
    group = source[start:stop]
    group = once(group, "position<u64>, word<u64>", "position<u64>, word<u64>, long-key<u64>, short-key<u64>")
    group = once(group, "  a := level6-window-index-key(heads, links, position, word)",
                 "  a := level6-window-index-known(heads, links, position, long-key, short-key)")
    source = source[:start] + group + source[stop:]
    start = source.index("level6-window-fill-group(heads<")
    stop = source.index("level6-window-prepare(head-row<", start)
    source = source[:start] + FILL + source[stop:]
    return once(source, "  indexed := level6-window-fill-group(heads, link-row, input, start, stop)",
                "  first := bt-word32(load-prefix(input, start))\n"
                "  indexed := level6-window-fill-group(heads, link-row, input, start, stop, level6-window-long-key(first), level6-window-short-key(first))")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("carried",))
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
    fragment.write_text(transform(control.read_text()))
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
