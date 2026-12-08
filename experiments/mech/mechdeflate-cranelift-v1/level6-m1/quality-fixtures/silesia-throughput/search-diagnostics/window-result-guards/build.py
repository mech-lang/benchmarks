"""Use the packed result directly for continuation decisions."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run



ADVANCE = """<level6-search-advance> := <{result<u64> chosen<u64> next<u64>}>

level6-window-advance(links<[u16]:1,98304>, input<[u8]>, position<u64>, found<u64>, best<u64>, offset<u64>, maximum<u64>, nice<u64>) => (out<level6-search-advance>) :=
  selected := bits/and(found, 65535u64)
  prior := bits/wrapping-sub(position, selected)
  width := extend-length(input, position, prior, 4u64, maximum)
  improved := width > best
  result := (improved? | true => width | false => best)
  chosen := (improved? | true => selected | false => offset)
  next := ((result < nice && found >= 131072u64)? | true => level6-window-next(links, prior, selected) | false => 0u64)
  out := {result: result, chosen: chosen, next: next}.

"""


def transform(source, mode):
    for suffix in ('', '-full'):
        name = 'level6-window-search' + suffix
        start = source.index(name+'(links<')
        end = source.index('level6-window-find-key'+suffix+'(link-row<',start)
        body = source[start:end]
        remaining = '  remaining := bits/shift-right-wrap(found, 16u64)\n'
        assert body.count(remaining) == 1
        body = body.replace(remaining, '')
        body = body.replace('remaining != 0u64?', 'found != 0u64?')
        body = body.replace('remaining > 1u64', 'found >= 131072u64')
        body = body.replace('bits/wrapping-sub(remaining, 1u64)',
                            'bits/wrapping-sub(bits/shift-right-wrap(found, 16u64), 1u64)')
        if mode == 'early-advance':
            a = body.index('  selected :=')
            z = body.index('  out := (next != 0u64?', a)
            maximum = '258u64' if suffix else 'maximum'
            nice = '65u64' if suffix else 'nice'
            body = body[:a] + f"""  step := (found != 0u64?
    | true => level6-window-advance(links, input, position, found, best, offset, {maximum}, {nice})
    | false => {{result: best, chosen: offset, next: 0u64}})
""" + body[z:].replace('(next != 0u64?', '(step.next != 0u64?').replace('key, next,', 'key, step.next,').replace('result, chosen,','step.result, step.chosen,').replace('bits/shift-left-wrap(result, 16u64), chosen','bits/shift-left-wrap(step.result, 16u64), step.chosen')
        source = source[:start] + body + source[end:]
    if mode == 'early-advance':
        at = source.index('level6-window-search(links<')
        source = source[:at] + ADVANCE + source[at:]
    return source


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("word-guards", "early-advance"))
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
