"""Compare two full words per match extension iteration."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run



PAIR = """// Both input reads are inside the admitted extension span.
level6-extend-word-pair(input<[u8]>, position<u64>, prior<u64>, length<u64>, maximum<u64>) => (out<u64>) :=
  following := bits/wrapping-add(length, 8u64)
  advanced := bits/wrapping-add(length, 16u64)
  enough := advanced <= maximum
  first := (enough? | true => word-difference(input, position, prior, length) | false => 0u64)
  second := (SECOND_GUARD? | true => word-difference(input, position, prior, following) | false => 0u64)
  different := bits/or(first, second)
  out := (enough?
    | false => extend-words(input, position, prior, length, maximum)
    | true => (different == 0u64?
      | true => level6-extend-word-pair(input, position, prior, advanced, maximum)
      | false => (first != 0u64?
        | true => bits/wrapping-add(length, bits/shift-right-wrap(bits/trailing-zeros(first), 3u64))
        | false => bits/wrapping-add(following, bits/shift-right-wrap(bits/trailing-zeros(second), 3u64))))).

level6-extend-pairs(input<[u8]>, position<u64>, prior<u64>, maximum<u64>) => (out<u64>) :=
  window! := (position + maximum <= sequence/length(input)) && (prior < position)
  out := level6-extend-word-pair(input, position, prior, 4u64, maximum).

"""


def transform(source, mode):
    start = source.index('<level6-search-advance> :=')
    finish = source.index('level6-window-search(links<', start)
    walk = source[start:finish]
    old = 'extend-length(input, position, prior, 4u64, maximum)'
    assert walk.count(old) == 1
    guard = 'enough && first == 0u64' if mode == 'pair-sequential' else 'enough'
    helper = PAIR.replace('SECOND_GUARD', guard)
    return source[:start] + helper + walk.replace(old,'level6-extend-pairs(input, position, prior, maximum)') + source[finish:]


def compile_variant(stage, mode, transform_source):
    root = stage.parent
    lab = root.parent
    current = json.loads((stage / "starting-qualification.json").read_text())
    control = Path(current["source"])
    driver = Path(current["compiler_driver"])
    settings = Path(current["unweighted_compiler_settings"])
    out = stage / mode
    out.mkdir()
    fragment = out / "fragment.mec"
    fragment.write_text(transform_source(control.read_text(), mode))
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


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("pair-sequential", "pair-eager"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    compile_variant(stage, args.mode, transform)


if __name__ == "__main__":
    main()
