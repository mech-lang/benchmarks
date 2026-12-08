"""Read paired hash heads before updating the prepared window."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


PREFILL = """// Read both positions' heads before the stores. In each hash table a
// collision gives the second position a predecessor from the first.
level6-window-index-two(heads<[u16]:1,98304>, links<[u16]:1,98304>, position<u64>, word<u64>) => (out<level6-window-rows>) :=
  next-word := bits/shift-right-wrap(word, 8u64)
  a4 := level6-window-head4(word)
  a3 := level6-window-head3(word)
  b4 := level6-window-head4(next-word)
  b3 := level6-window-head3(next-word)
  old-a4 := bt-word16(heads[a4])
  old-a3 := bt-word16(heads[a3])
  old-b4 := bt-word16(heads[b4])
  old-b3 := bt-word16(heads[b3])
  ordinal := bits/wrapping-add(32768u64, bits/and(position, 32767u64))
  successor := bits/wrapping-add(ordinal, 1u64)
  prior-b4 := (a4 == b4? | true => ordinal | false => old-b4)
  prior-b3 := (a3 == b3? | true => ordinal | false => old-b3)
  next-position := bits/wrapping-add(position, 1u64)
  ~indexed := heads
  indexed[a4] = bt-narrow16(ordinal)
  indexed[a3] = bt-narrow16(ordinal)
  indexed[b4] = bt-narrow16(successor)
  indexed[b3] = bt-narrow16(successor)
  ~distances := links
  distances[level6-window-slot4(position)] = bt-narrow16(bits/wrapping-sub(ordinal, old-a4))
  distances[level6-window-slot3(position)] = bt-narrow16(bits/wrapping-sub(ordinal, old-a3))
  distances[level6-window-slot4(next-position)] = bt-narrow16(bits/wrapping-sub(successor, prior-b4))
  distances[level6-window-slot3(next-position)] = bt-narrow16(bits/wrapping-sub(successor, prior-b3))
  out := {heads: indexed, links: distances}.

level6-window-index-group(heads<[u16]:1,98304>, links<[u16]:1,98304>, position<u64>, word<u64>) => (out<level6-window-rows>) :=
  first := level6-window-index-two(heads, links, position, word)
  out := level6-window-index-two(first.heads, first.links, bits/wrapping-add(position, 2u64), bits/shift-right-wrap(word, 16u64)).

"""


def transform(source):
    start = source.index("level6-window-index-group(heads<")
    stop = source.index("level6-window-fill-group(heads<", start)
    return source[:start] + PREFILL + source[stop:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("paired",))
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
