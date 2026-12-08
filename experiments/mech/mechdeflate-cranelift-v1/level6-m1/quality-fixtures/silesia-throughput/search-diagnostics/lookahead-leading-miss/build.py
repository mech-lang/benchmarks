"""Charge and skip a leading lookahead candidate with a known miss."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def transform(source):
    begin = source.index('level6-window-find(link-row<')
    end = source.index('// The split counters', begin)
    section = source[begin:end]
    section = section.replace('attempts<u64>) =>', 'attempts<u64>, excluded<u64>) =>')
    assert section.count('excluded<u64>') == 3
    old = """  admit-long := (previous < 32768u64) && (floor < nice) && (has-prefix || reserved-seed)
  out := ((admit-short || admit-long)?
    | true => level6-window-find-key(link-row, indexed-through, input, position, floor, maximum, nice, attempts, previous, short-distance, admit-short, admit-long)
    | false => bits/shift-left-wrap(floor, 16u64))."""
    new = """  admit-long := (previous < 32768u64) && (floor < nice) && (has-prefix || reserved-seed)
  skip := admit-long && excluded != 0u64 && previous == excluded && attempts > 1u64
  first := (skip?
    | true => level6-window-next(link-row, bits/wrapping-sub(position, previous), previous)
    | false => previous)
  visits := (skip? | true => attempts - 1u64 | false => attempts)
  live := admit-long && (!skip || first != 0u64)
  out := ((admit-short || live)?
    | true => level6-window-find-key(link-row, indexed-through, input, position, floor, maximum, nice, visits, first, short-distance, admit-short, live)
    | false => bits/shift-left-wrap(floor, 16u64))."""
    section = once(section, old, new)
    old_call = 'position, floor, maximum, attempts)'
    assert section.count(old_call) == 2
    section = section.replace(old_call, 'position, floor, maximum, attempts, excluded)')
    source = source[:begin] + section + source[end:]
    source = once(source,
                  'level6-window-find(links, through, input, position, floor, maximum, 35u64)',
                  'level6-window-find(links, through, input, position, floor, maximum, 35u64, 0u64)')
    source = once(source,
                  '  next := (possible?\n    | true => level6-reference-probe(head-row, link-row, indexed-through, input, position + 1u64, input-length, floor, 17u64)',
                  '  excluded := (length >= 4u64? | true => distance | false => 0u64)\n'
                  '  next := (possible?\n    | true => level6-reference-probe(head-row, link-row, indexed-through, input, position + 1u64, input-length, floor, 17u64, excluded)')
    return source


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("exclude",))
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
