"""Keep the literal seek read-only and tally its returned range."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


TALLY = """// Minimum-match and split checks run outside the seek. Tally its
// literal range before passing the frequencies back to the parser.
level6-tally-literal-span(input<[u8]>, freqs<[u32]>, position<u64>, stop<u64>) => (out<[u32]>) :=
  out := (position < stop?
    | true => level6-tally-literal-span(input, optimal-tally-increment(freqs, byte-readable(input, position)), bits/wrapping-add(position, 1u64), stop)
    | false => freqs).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def transform(source):
    start = source.index('<level6-literal-run> :=')
    stop = source.index('// With only literals', start)
    seek = source[start:stop]
    seek = once(seek, '<{frequencies<[u32]> position<u64> word<u64>}>', '<{position<u64> word<u64>}>')
    seek = once(seek, 'through<u64>, freqs<[u32]>, position<u64>', 'through<u64>, position<u64>')
    seek = once(seek, 'through, optimal-tally-increment(freqs, byte-readable(input, position)),', 'through,')
    seek = once(seek, '{frequencies: freqs, position: position, word: word}', '{position: position, word: word}')
    source = source[:start] + seek + TALLY + source[stop:]
    source = once(source, 'level6-window-seek(input, link-row, indexed-through, freqs, position,',
                  'level6-window-seek(input, link-row, indexed-through, position,')
    return once(source, '  counted := found.frequencies',
                '  counted := level6-tally-literal-span(input, freqs, position, found.position)')


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("deferred",))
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
