"""Use prepared ranges to bound the suffix read of a Level 6 probe."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run



ENDING = """// Only entered for a position with a complete 258-byte window.
// Each admitted floor is below 65, so its four-byte ending fits.
level6-window-ending-full(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, tail<u64>, distance<u64>, attempts<u64>, through<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  early := (at < through? | true => level6-window-current(links, at) >= 32768u64 | false => false)
  out := (early?
    | true => 0u64
    | false => level6-window-suffix(links, input, position, key, at, prefix-readable(input, at), distance, attempts)).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def transform(source, mode):
    search = source.index('level6-window-search(links<')
    probe = source.index('level6-window-probe-live(head-row<', search)
    full = source[search:probe]
    for name in ('search', 'find-key', 'find'):
        full = full.replace(f'level6-window-{name}(', f'level6-window-{name}-full(')
    full = once(full, 'level6-window-ending(links, input', 'level6-window-ending-full(links, input')
    full = once(full, '  key := load-prefix(input, position)', '  key := prefix-readable(input, position)')
    full = once(full, 'maximum<u64>, nice<u64>, through<u64>', 'through<u64>')
    full = once(full, 'extend-length(input, position, prior, 4u64, maximum)', 'extend-length(input, position, prior, 4u64, 258u64)')
    full = once(full, 'result < nice &&', 'result < 65u64 &&')
    full = once(full, 'result, chosen, maximum, nice, through', 'result, chosen, through')
    full = once(full, 'floor<u64>, maximum<u64>, nice<u64>, attempts<u64>', 'floor<u64>, attempts<u64>')
    full = once(full, 'best, short, maximum, nice, indexed-through', 'best, short, indexed-through')
    full = once(full, 'floor<u64>, maximum<u64>, attempts<u64>', 'floor<u64>, attempts<u64>')
    full = once(full, '  nice := bt-minimum(maximum, 65u64)\n', '')
    full = once(full, 'floor < nice', 'floor < 65u64')
    full = once(full, 'position, floor, maximum, nice, attempts,', 'position, floor, attempts,')
    ending = ENDING
    region = ''
    if mode == 'readable':
        start = source.index('#WindowSuffix(links<')
        end = source.index('level6-window-prefix(links<', start)
        region = source[start:end].replace('#WindowSuffix(', '#WindowSuffixReadable(')
        # The existing distance guard bounds candidate between zero and at.
        region = once(region, 'ending := load-prefix(input, candidate)', 'ending := prefix-readable(input, candidate)')
        start = source.index('level6-window-suffix(links<', end)
        end = source.index('// Moving both', start)
        region += source[start:end].replace('level6-window-suffix(', 'level6-window-suffix-readable(').replace('#WindowSuffix(', '#WindowSuffixReadable(')
        ending = ending.replace('level6-window-suffix(', 'level6-window-suffix-readable(')
    result = source[:probe] + region + ending + full + source[probe:]
    for link in ('links, through, input, position, floor, 258u64, 35u64',
                 'links, through, input, position + 1u64, floor, 258u64, 17u64'):
        result = once(result, 'level6-window-find(' + link,
                      'level6-window-find-full(' + link.replace('258u64, ', ''))
    return result


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("ending", "readable"))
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
