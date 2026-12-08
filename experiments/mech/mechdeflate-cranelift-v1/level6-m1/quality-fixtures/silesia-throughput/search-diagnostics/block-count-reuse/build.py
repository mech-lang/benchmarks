"""Reuse the Level 6 parser's observation and match counts."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


PAIR_COUNTS = """// Each literal class pair covers an adjacent, even and odd symbol.
level6-reference-count-pair(freqs<[u32]>, at<u64>, stop<u64>, even<u64>, odd<u64>) => (out<(u32,u32)>) :=
  out := (at < stop?
    | true => level6-reference-count-pair(freqs, at + 2u64, stop, even + bt-word32(huff-get32(freqs, at)), odd + bt-word32(huff-get32(freqs, at + 1u64)))
    | false => (bt-narrow32(even), bt-narrow32(odd))).

level6-reference-counted-observations(freqs<[u32]>, matches<u64>) => (out<[u32]>) :=
  (zero, one) := level6-reference-count-pair(freqs, 0u64, 64u64, 0u64, 0u64)
  (two, three) := level6-reference-count-pair(freqs, 64u64, 128u64, 0u64, 0u64)
  (four, five) := level6-reference-count-pair(freqs, 128u64, 192u64, 0u64, 0u64)
  (six, seven) := level6-reference-count-pair(freqs, 192u64, 256u64, 0u64, 0u64)
  short := level6-reference-class-total(freqs, 257u64, 263u64, 1u64, 0u64)
  long := bt-narrow32(matches - bt-word32(short))
  ~counts := [0u32 | i <- 0u64..=9u64]
  counts[1u64] = zero
  counts[2u64] = one
  counts[3u64] = two
  counts[4u64] = three
  counts[5u64] = four
  counts[6u64] = five
  counts[7u64] = six
  counts[8u64] = seven
  counts[9u64] = short
  counts[10u64] = long
  out := counts.

// The signed deviations sum to zero because the bins count each
// observation once. Twice the positive deviations is the absolute sum.
level6-reference-positive-delta(total<[u32]>, old<[u32]>, count<u64>, old-count<u64>, index<u64>, delta<u64>) => (out<u64>) :=
  active := index < 10u64
  actual := (active? | true => bt-word32(huff-get32(total, index)) * old-count | false => 0u64)
  expected := (active? | true => bt-word32(huff-get32(old, index)) * count | false => 0u64)
  extra := bt-saturating-sub(actual, expected)
  out := (active?
    | true => level6-reference-positive-delta(total, old, count, old-count, index + 1u64, delta + extra)
    | false => delta * 2u64).

level6-reference-counted-split(total<[u32]>, old<[u32]>, count<u64>, old-count<u64>, length<u64>) => (out<bool>) :=
  out := (old-count > 0u64?
    | true => optimal-end-check-delta(level6-reference-positive-delta(total, old, count, old-count, 0u64, 0u64), count - old-count, old-count, length) != 0u64
    | false => false).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def transform(source, shared, counted_split):
    first = source.index('level6-reference-block(input<')
    end = source.index('level6-alphabet-population(', first)
    block = source[first:end]
    remainder = source[end:]
    block = once(block, '  observed := (recalc? | true => level6-reference-observed-minimum(freqs) | false => minimum)',
                 '  literals := observations - sequence/length(tokens)\n'
                 '  cutoff := bits/shift-right-wrap(literals, 10u64)\n'
                 '  observed := (recalc? | true => optimal-choose-minimum(optimal-cost-count-used(freqs, cutoff, 0u64, 0u64)) | false => minimum)')
    if counted_split:
        block = once(block, 'level6-reference-observations(step.frequencies)',
                     'level6-reference-counted-observations(step.frequencies, sequence/length(step.tokens))')
        block = once(block, 'level6-reference-should-split(new, old, step.observations',
                     'level6-reference-counted-split(new, old, step.observations')
        block = PAIR_COUNTS + block
        shared = once(shared,
                      'optimal-end-check-present(fresh<[u32]>, total<[u32]>, num-fresh<u64>, num-total<u64>, block-length<u64>) => (out<u64>) :=\n'
                      '  delta := optimal-observation-delta(fresh, total, num-fresh, num-total, 0u64, 0u64)\n',
                      'optimal-end-check-delta(delta<u64>, num-fresh<u64>, num-total<u64>, block-length<u64>) => (out<u64>) :=\n')
        before = 'optimal-end-block-check(fresh<[u32]>'
        shared = once(shared, before,
                      'optimal-end-check-present(fresh<[u32]>, total<[u32]>, num-fresh<u64>, num-total<u64>, block-length<u64>) => (out<u64>) :=\n'
                      '  delta := optimal-observation-delta(fresh, total, num-fresh, num-total, 0u64, 0u64)\n'
                      '  out := optimal-end-check-delta(delta, num-fresh, num-total, block-length).\n\n' + before)
    return source[:first] + block + remainder, shared


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("minimum", "split"))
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
    library = lab.parent / "compiler/libraries/mechdeflate"
    original_shared = library / "mechdeflate.mec"
    edited, shared = transform(control.read_text(), original_shared.read_text(), args.mode == "split")
    fragment = out / "fragment.mec"
    fragment.write_text(edited)
    assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
    encoder = out / "encoder.mec"
    encoder.write_bytes(assemble(shared.encode(), fragment.read_bytes()).replace(b"<[u8]>", b"<[u8]:1,_>"))
    copy2(settings, out / "compiler.mcfg")
    with (out / "plan.log").open("w") as log:
        run([lab / "quality-round/row-geometry/plan", encoder, out / "program.mecb"],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    native = out / "native"
    with (out / "emit.log").open("w") as log:
        run(["python3", "-B", driver.parent / "emit.py", out, native, "--driver", driver],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    suite = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = suite / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator,
             "-o", out / "worker"], cwd=lab, stdout=log, stderr=STDOUT, check=True)
    pins = {key: sha256(path.read_bytes()).hexdigest() for key, path in {
        "source": fragment, "source_control": control, "shared_original": original_shared, "driver": driver,
        "settings": settings, "canonical": out / "program.mecb", "program": native / "program.o",
        "worker": out / "worker", "control": Path(current["worker"]) }.items()}
    (out / "build-pins.json").write_text(json.dumps(pins, indent=2) + "\n")
    print(out / "worker", flush=True)


if __name__ == "__main__":
    main()
