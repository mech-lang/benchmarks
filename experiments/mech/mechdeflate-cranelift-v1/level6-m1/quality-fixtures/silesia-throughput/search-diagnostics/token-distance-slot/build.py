"""Reuse the distance symbol already selected while tallying a match."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run



TOKEN = """// All block-relative match positions fit in the middle 32 bits.
level6-token-with-slot(at<u64>, length<u64>, distance<u64>, slot<u64>) => (out<u64>) :=
  fields := bits/or(bits/shift-left-wrap(at, 25u64), bits/or(bits/shift-left-wrap(distance, 9u64), length))
  out := bits/or(fields, bits/shift-left-wrap(slot, 57u64)).

"""

TALLY = """level6-tally-distance-slot(freqs<[u32]>, length<u64>, slot<u64>) => (out<[u32]>) :=
  length-slot<u64> := huff-get8(deflate-table-length-slots, length)
  litlen := optimal-tally-increment(freqs, bits/wrapping-add(257u64, length-slot))
  out := optimal-tally-increment(litlen, bits/wrapping-add(288u64, slot)).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new, 1)


def transform(source, mode):
    name = 'level6-reference-record-match(head-row<'
    source = once(source, name, TOKEN+TALLY+name)
    slot = ('optimal-offset-slot(distance, deflate-table-offset-slots)'
            if mode == 'table-slot' else 'level6-offset-slot(distance)')
    source = once(source, """  token := bits/or(bits/shift-left-wrap(at, 25u64), bits/or(bits/shift-left-wrap(distance, 9u64), length))
  counted := optimal-packed-tally-match(freqs, length, distance, deflate-table-length-slots, deflate-table-offset-slots)""",
                  f"""  slot := {slot}
  token := level6-token-with-slot(at, length, distance, slot)
  counted := level6-tally-distance-slot(freqs, length, slot)""")
    source = once(source, """level6-period-token(at<u64>, length<u64>, distance<u64>) => (out<u64>) :=
  out := bits/or(bits/shift-left-wrap(at, 25u64), bits/or(bits/shift-left-wrap(distance, 9u64), length)).""",
                  """level6-period-token(at<u64>, length<u64>, distance<u64>) => (out<u64>) :=
  out := level6-token-with-slot(at, length, distance, level6-offset-slot(distance)).""")

    previous_position = 'begin + bits/shift-right-wrap(token, 25u64)'
    assert source.count(previous_position) == 3
    source = source.replace(previous_position, 'begin + bits/and(bits/shift-right-wrap(token, 25u64), 4294967295u64)')
    source = once(source, 'huff-get32(deflate-packed-writer-recipes, length)), level6-offset-slot(distance))',
                          'huff-get32(deflate-packed-writer-recipes, length)), bits/shift-right-wrap(token, 57u64))')
    source = once(source, 'level6-match-coded(length, distance, lengths, offsets, level6-offset-slot(distance))',
                          'level6-match-coded(length, distance, lengths, offsets, bits/shift-right-wrap(token, 57u64))')
    start = source.index('level6-small-frequencies(input<')
    end = source.index('// A short block', start)
    tally = source[start:end]
    tally = once(tally, 'distance := bits/and(bits/shift-right-wrap(token, 9u64), 65535u64)',
                 'slot := bits/shift-right-wrap(token, 57u64)')
    tally = once(tally, 'optimal-packed-tally-match(literals, length, distance, deflate-table-length-slots, deflate-table-offset-slots)',
                 'level6-tally-distance-slot(literals, length, slot)')
    return source[:start] + tally + source[end:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("table-slot", "calculated-slot"))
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
