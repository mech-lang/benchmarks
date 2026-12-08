"""Use four-byte bucket identity after an overlapping suffix matches."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run



SPECIALIZED = """// An equal suffix at offset one establishes bytes one through three.
// The four-byte hash cannot collide when only byte zero differs.
// A full history window excludes the special seed at position zero.
#WindowSuffixShiftOne(links<[u16]:1,98304>, input<[u8]>, position<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => <u64>
  | :Read(distance<u64>, attempts<u64>)
  | :Choose(distance<u64>, attempts<u64>, next<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowSuffixShiftOne(links, input, position, tail-key, distance, attempts) -> :Read(distance, attempts)
  :Read(distance, attempts)
    | distance >= 32768u64 -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        next := bits/wrapping-add(distance, level6-window-current(links, prior))
        ending := prefix-readable(input, bits/wrapping-add(prior, 1u64))
      } -> :Choose(distance, attempts, next, ending)
  :Choose(distance, attempts, next, ending)
    | ending == tail-key -> :Done(level6-reference-found(distance, attempts))
    | attempts <= 1u64 -> :Done(0u64)
    | * -> :Read(next, bits/wrapping-sub(attempts, 1u64))
  :Done(word) => word.

level6-window-suffix-shift-one(links<[u16]:1,98304>, input<[u8]>, position<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  first := (distance == 0u64? | true => 32768u64 | false => distance)
  out := #WindowSuffixShiftOne(links, input, position, tail-key, first, attempts).

"""


def transform(source, mode):
    if mode == 'shared-guard':
        old = "  out := (ending == tail-key? | true => prefix-readable(input, prior) == key | false => false)."
        new = """  out := (ending == tail-key?
    | true => ((position >= 32768u64 && suffix-at == bits/wrapping-add(position, 1u64))?
      | true => true
      | false => prefix-readable(input, prior) == key)
    | false => false)."""
        assert source.count(old) == 1
        source = source.replace(old, new)
        source = source.replace("level6-window-compares-prefix(input<[u8]>, prior<u64>,",
                                "level6-window-compares-prefix(input<[u8]>, position<u64>, suffix-at<u64>, prior<u64>,")
        return source.replace("level6-window-compares-prefix(input, prior,",
                              "level6-window-compares-prefix(input, position, suffix-at, prior,")
    start = source.index('level6-window-ending-full(links<')
    end = source.index('level6-window-search-full(links<', start)
    ending = source[start:end]
    old = '    | false => level6-window-suffix(links, input, position, key, at, prefix-readable(input, at), distance, attempts)).'
    assert ending.count(old) == 1
    ending = ending.replace(old, """    | false => ((tail == 1u64 && position >= 32768u64)?
      | true => level6-window-suffix-shift-one(links, input, position, prefix-readable(input, at), distance, attempts)
      | false => level6-window-suffix(links, input, position, key, at, prefix-readable(input, at), distance, attempts))).""")
    return source[:start] + SPECIALIZED + ending + source[end:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("shared-guard", "separate-loop"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    current = json.loads((stage / "starting-qualification.json").read_text())
    control = Path(current["source"])
    driver = Path(current["compiler_driver"])
    settings = Path(current["unweighted_compiler_settings"])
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
