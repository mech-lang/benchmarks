"""Isolate the initial prefix search from subsequent suffix visits."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run



def split_search(source, full):
    name = 'level6-window-search-full' if full else 'level6-window-search'
    ending = 'level6-window-ending-full' if full else 'level6-window-ending'
    signature = source.index(name + '(links<')
    after = source.index('level6-window-find-key' + ('-full' if full else '') + '(link-row<', signature)
    old = source[signature:after]
    dispatch_end = old.index('  selected :=')
    start = old.splitlines()[0]
    context = ', through' if full else ', maximum, nice, through'
    maximum = '258u64' if full else 'maximum'
    nice = '65u64' if full else 'nice'

    suffix = start.replace(name+'(', name+'-suffix(') + f"""
  tail := bits/wrapping-sub(best, 3u64)
  found := {ending}(links, input, position, key, tail, distance, attempts, through)
"""
    suffix += old[dispatch_end:].replace(name+'(', name+'-suffix(')

    prefix = start.replace(name+'(', name+'-prefix(') + f"""
  found := level6-window-prefix(links, input, position, key, distance, attempts)
  selected := bits/and(found, 65535u64)
  remaining := bits/shift-right-wrap(found, 16u64)
  prior := bits/wrapping-sub(position, selected)
  width := (remaining != 0u64? | true => extend-length(input, position, prior, 4u64, {maximum}) | false => best)
  chosen := (remaining != 0u64? | true => selected | false => offset)
  next := ((width < {nice} && remaining > 1u64)? | true => level6-window-next(links, prior, selected) | false => 0u64)
  out := (next != 0u64?
    | true => {name}-suffix(links, input, position, key, next, bits/wrapping-sub(remaining, 1u64), width, chosen{context})
    | false => bits/or(bits/shift-left-wrap(width, 16u64), chosen)).

"""
    operands = 'links, input, position, key, distance, attempts, best, offset' + context
    wrapper = start + f"""
  out := (best < 4u64?
    | true => {name}-prefix({operands})
    | false => {name}-suffix({operands})).

"""
    return source[:signature] + suffix + prefix + wrapper + source[after:]


def transform(source, mode):
    if mode != 'generic-probes':
        source = split_search(source, full=True)
    return split_search(source, full=False) if mode != 'initial-probe' else source


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("initial-probe", "generic-probes", "all-probes"))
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
