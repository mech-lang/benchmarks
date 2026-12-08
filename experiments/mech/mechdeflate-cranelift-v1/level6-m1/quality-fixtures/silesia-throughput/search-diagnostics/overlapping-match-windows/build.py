"""Combine overlapping exact prefix and suffix comparisons in Mech."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


OVERLAP = """// A suffix starting within the first four bytes makes one contiguous
// prefix when combined with the initial four-byte comparison.
#WindowOverlap(links<[u16]:1,98304>, input<[u8]>, position<u64>, query<u64>, shift<u64>, start<u64>, depth<u64>) => <u64>
  | :Read(distance<u64>, attempts<u64>)
  | :Choose(distance<u64>, attempts<u64>, next<u64>, same<bool>)
  | :Done(word<u64>).
#WindowOverlap(links, input, position, query, shift, start, depth) -> :Read(start, depth)
  :Read(distance, attempts)
    | distance == 0u64 || distance >= 32768u64 || distance > position -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        word := word-readable(input, prior)
        same := bits/shift-left-wrap(bits/xor(word, query), shift) == 0u64
        next := bits/wrapping-add(distance, level6-window-current(links, prior))
      } -> :Choose(distance, attempts, next, same)
  :Choose(distance, attempts, next, same)
    | same -> :Done(level6-reference-found(distance, attempts))
    | attempts <= 1u64 -> :Done(0u64)
    | * -> :Read(next, bits/wrapping-sub(attempts, 1u64))
  :Done(word) => word.

level6-window-overlap-ending(links<[u16]:1,98304>, input<[u8]>, position<u64>, tail<u64>, distance<u64>, attempts<u64>, through<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  early := (at < through? | true => level6-window-current(links, at) >= 32768u64 | false => false)
  shift := bits/shift-left-wrap(bits/wrapping-sub(4u64, tail), 3u64)
  out := (early?
    | true => 0u64
    | false => #WindowOverlap(links, input, position, word-readable(input, position), shift, distance, attempts)).

"""


def transform(source, merged):
    first = source.index("level6-window-search(links<")
    stop = source.index("level6-window-find-key(", first)
    search = source[first:stop]
    verified = """  covered := (tail <= 4u64? | true => 4u64 + tail | false => 4u64)
"""
    old = "  width := (remaining != 0u64? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)"
    new = "  width := (remaining != 0u64? | true => extend-length(input, position, prior, covered, maximum) | false => best)"
    assert search.count(old) == 1
    search = search.replace(old, verified + new)
    if merged:
        old = """  found := (tail != 0u64?
    | true => level6-window-ending(links, input, position, key, tail, distance, attempts, through)
    | false => level6-window-prefix(links, input, position, key, distance, attempts))"""
        new = """  combined := tail != 0u64 && tail <= 4u64 && maximum >= 8u64
  found := (combined?
    | true => level6-window-overlap-ending(links, input, position, tail, distance, attempts, through)
    | false => (tail != 0u64?
      | true => level6-window-ending(links, input, position, key, tail, distance, attempts, through)
      | false => level6-window-prefix(links, input, position, key, distance, attempts)))"""
        assert search.count(old) == 1
        search = OVERLAP + search.replace(old, new)
    return source[:first] + search + source[stop:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("extend", "merged"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    current = json.loads((root / "latest-qualified.json").read_text())
    control = Path(current["source"])
    driver = Path(current["compiler_driver"])
    settings = Path(current["artifact"]) / "compiler.mcfg"
    out = stage / args.mode
    out.mkdir()
    fragment = out / "fragment.mec"
    fragment.write_text(transform(control.read_text(), merged=args.mode == "merged"))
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
