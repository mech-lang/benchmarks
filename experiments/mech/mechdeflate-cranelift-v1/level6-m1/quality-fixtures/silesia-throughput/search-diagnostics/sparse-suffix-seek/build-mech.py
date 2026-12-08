"""Seek an exact sole suffix candidate using the existing rows."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


NATIVE = """// Test membership in the remaining prefix visits without reading any
// prefix or suffix bytes during the seek.
#WindowSeekTarget(links<[u16]:1,98304>, position<u64>, target<u64>, initial<u64>, attempts<u64>) => <bool>
  | :Visit(distance<u64>, depth<u64>)
  | :Done(found<bool>).
#WindowSeekTarget(links, position, target, initial, attempts) -> :Visit(initial, attempts)
  :Visit(distance, depth)
    | distance == 0u64 || distance > target || depth == 0u64 -> :Done(false)
    | distance == target -> :Done(true)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        next := bits/wrapping-add(distance, level6-window-current(links, prior))
      } -> :Visit(next, bits/wrapping-sub(depth, 1u64))
  :Done(found) => found.

// A position that improves this length must match this suffix. With one
// eligible suffix position, the successful seek needs only one visit.
level6-window-sole-seek(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, at<u64>, tail-key<u32>, first<u64>, latest<u64>, attempts<u64>) => (out<u64>) :=
  suffix-position := bits/wrapping-sub(at, latest)
  older := bits/wrapping-add(latest, level6-window-current(links, suffix-position))
  only := older >= 32768u64 || older > position
  viable := (only && latest >= first && latest <= position?
    | true => level6-window-compares-prefix(input, bits/wrapping-sub(position, latest), key, tail-key, prefix-readable(input, suffix-position))
    | false => false)
  found := (viable? | true => #WindowSeekTarget(links, position, latest, first, attempts) | false => false)
  out := (!only? | true => 18446744073709551615u64
    | false => (found? | true => level6-reference-found(latest, 1u64) | false => 0u64)).

level6-window-seek-ending(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, at<u64>, distance<u64>, attempts<u64>, latest<u64>) => (out<u64>) :=
  tail-key := prefix-readable(input, at)
  admitted := distance != 0u64 && attempts >= 8u64 && latest != 0u64 && latest <= at && latest < 32768u64 @EXTRA@
  known := (admitted?
    | true => level6-window-sole-seek(links, input, position, key, at, tail-key, distance, latest, attempts)
    | false => 18446744073709551615u64)
  out := (known != 18446744073709551615u64?
    | true => known
    | false => level6-window-suffix(links, input, position, key, at, tail-key, distance, attempts)).

// A missing live suffix excludes every candidate that could improve.
level6-window-ending(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, tail<u64>, distance<u64>, attempts<u64>, through<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  latest := (at < through? | true => level6-window-current(links, at) | false => 0u64)
  available := sequence/length(input)
  out := ((latest >= 32768u64 || available < 4u64)?
    | true => 0u64
    | false => ((at <= available - 4u64)?
      | true => level6-window-seek-ending(links, input, position, key, at, distance, attempts, latest)
      | false => 0u64)).

"""


MATCHING_HEADS = """// When both heads name the same candidate, a successful byte check
// can return before loading the next prefix link.
level6-window-check-heads(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, at<u64>, distance<u64>, attempts<u64>, latest<u64>) => (out<u64>) :=
  tail-key := prefix-readable(input, at)
  aligned := distance == latest && distance != 0u64 && distance <= position && attempts != 0u64
  hit := (aligned?
    | true => level6-window-compares-prefix(input, bits/wrapping-sub(position, distance), key, tail-key, prefix-readable(input, bits/wrapping-sub(at, distance)))
    | false => false)
  out := (hit? | true => level6-reference-found(distance, attempts)
    | false => level6-window-suffix(links, input, position, key, at, tail-key, distance, attempts)).

level6-window-ending(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, tail<u64>, distance<u64>, attempts<u64>, through<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  latest := (at < through? | true => level6-window-current(links, at) | false => 0u64)
  available := sequence/length(input)
  out := ((latest >= 32768u64 || available < 4u64)?
    | true => 0u64
    | false => ((at <= available - 4u64)?
      | true => level6-window-check-heads(links, input, position, key, at, distance, attempts, latest)
      | false => 0u64)).

"""


def transform(source, mode):
    start = source.index("// Moving both sides of a possible match forward")
    end = source.index("level6-window-search(links<", start)
    if mode == 'matching-heads':
        return source[:start] + MATCHING_HEADS + source[end:]
    extra = "&& latest >= 512u64 && latest > distance" if mode == 'far-seek' else ""
    return source[:start] + NATIVE.replace("@EXTRA@", extra) + source[end:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("sole-seek", "far-seek", "matching-heads"))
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
