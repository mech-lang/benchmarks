"""Build Level 6 lookahead over a prepared scan range."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run



LOOKAHEAD = """// The scan range admits a complete lookahead at position + 1.
// The shifted ending still uses a link only when it lies in this fill.
level6-prepared-lookahead(input<[u8]>, links<[u16]:1,98304>, through<u64>, position<u64>, length<u64>, distance<u64>) => (out<u64>) :=
  look := length < 65u64
  gap := level6-lookahead-suffix-gap(links, through, position, length, look)
  possible := look && gap < 32768u64
  floor := (gap != 0u64 && possible?
    | true => level6-lookahead-floor(length, distance, gap, 65u64)
    | false => length - 1u64)
  out := (possible?
    | true => level6-window-find(links, through, input, position + 1u64, floor, 258u64, 17u64)
    | false => 0u64).

"""

COUNTED = """level6-reference-lazy-prepared(input<[u8]>, head-row<[u16]:1,98304>, link-row<[u16]:1,98304>, through<u64>, tokens<[u64]>, freqs<[u32]>, observations<u64>, position<u64>, begin<u64>, input-length<u64>, limit<u64>, length<u64>, distance<u64>) => (out<level6-parse-step>) :=
  next := level6-prepared-lookahead(input, link-row, through, position, length, distance)
  next-length := bits/shift-right-wrap(next, 16u64)
  next-distance := bits/and(next, 65535u64)
  defer := level6-reference-prefers-next(length, distance, next-length, next-distance)
  at := position + 1u64
  counted := (defer? | true => optimal-tally-increment(freqs, byte-readable(input, position)) | false => freqs)
  count := observations + 1u64
  out := (defer?
    | true => (at < limit?
      | true => level6-reference-lazy-prepared(input, head-row, link-row, through, tokens, counted, count, at, begin, input-length, limit, next-length, next-distance)
      | false => level6-reference-lazy(input, head-row, link-row, through, tokens, counted, count, at, begin, input-length, next-length, next-distance))
    | false => level6-reference-accept(head-row, link-row, through, tokens, freqs, observations, position, begin, length, distance)).

"""

BATCHED = """<level6-prepared-choice> := <{position<u64> word<u64>}>

level6-prepared-choice(input<[u8]>, links<[u16]:1,98304>, through<u64>, position<u64>, limit<u64>, current<u64>) => (out<level6-prepared-choice>) :=
  length := bits/shift-right-wrap(current, 16u64)
  distance := bits/and(current, 65535u64)
  active := position < limit
  next := (active? | true => level6-prepared-lookahead(input, links, through, position, length, distance) | false => 0u64)
  next-length := bits/shift-right-wrap(next, 16u64)
  next-distance := bits/and(next, 65535u64)
  defer := level6-reference-prefers-next(length, distance, next-length, next-distance)
  out := (defer?
    | true => level6-prepared-choice(input, links, through, position + 1u64, limit, next)
    | false => {position: position, word: current}).

level6-reference-lazy-prepared(input<[u8]>, head-row<[u16]:1,98304>, link-row<[u16]:1,98304>, through<u64>, tokens<[u64]>, freqs<[u32]>, observations<u64>, position<u64>, begin<u64>, input-length<u64>, limit<u64>, length<u64>, distance<u64>) => (out<level6-parse-step>) :=
  initial := bits/or(bits/shift-left-wrap(length, 16u64), distance)
  selected := level6-prepared-choice(input, link-row, through, position, limit, initial)
  literals := selected.position - position
  counted := (literals != 0u64? | true => optimal-literal-counts(input, position, literals, 0u64, freqs) | false => freqs)
  count := observations + literals
  width := bits/shift-right-wrap(selected.word, 16u64)
  offset := bits/and(selected.word, 65535u64)
  out := (selected.position < limit?
    | true => level6-reference-accept(head-row, link-row, through, tokens, counted, count, selected.position, begin, width, offset)
    | false => level6-reference-lazy(input, head-row, link-row, through, tokens, counted, count, selected.position, begin, input-length, width, offset)).

"""


def transform(source, mode):
    start = source.index('level6-reference-scan-full(input<')
    end = source.index('level6-reference-block(input<', start)
    scan = source[start:end]
    original = 'level6-reference-lazy(input, head-row, link-row, indexed-through, tokens, counted, seen, found.position, begin, input-length, width, distance)'
    assert scan.count(original) == 1
    scan = scan.replace(original, original.replace('reference-lazy(', 'reference-lazy-prepared(')
                        .replace('input-length, width', 'input-length, limit, width'))
    full = 'input-length >= 258u64 && limit <= bt-saturating-sub(input-length, 257u64)'
    assert scan.count(full) == 1
    scan = scan.replace(full, 'input-length >= 258u64 && limit <= bt-saturating-sub(input-length, 258u64) && limit < indexed-through')
    return source[:start] + LOOKAHEAD + (COUNTED if mode == 'counted' else BATCHED) + scan + source[end:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("counted", "batched"))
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
