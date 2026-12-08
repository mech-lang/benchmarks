"""Use the entire distance window where both candidate reads are admitted."""

from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import run

stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
old = (root / "window-suffix-monotone.mec").read_text()
first = old.index("#WindowSuffix(links<")
last = old.index("level6-window-prefix(links<", first)

# call sites admit suffix-at + 4 before entering either loop.
# After the first window, every allowed distance also fits position.
walk = old[first:last].replace("#WindowSuffix", "#WindowInteriorSuffix")
for previous, replacement in (
    ("    | distance > suffix-at -> :Done(0u64)\n", ""),
    ("prior := bits/wrapping-sub(position, distance)", "prior := position - distance"),
    ("candidate := bits/wrapping-sub(suffix-at, distance)", "candidate := suffix-at - distance"),
    ("ending := load-prefix(input, candidate)", "ending := prefix-readable(input, candidate)"),
):
    assert walk.count(previous) == 1, previous
    walk = walk.replace(previous, replacement)
data = old[:last] + walk + old[last:]
previous = "  out := #WindowSuffix(links, input, position, key, suffix-at, tail-key, first, attempts)."
assert data.count(previous) == 1
data = data.replace(previous, """  interior := (position >= 32767u64) && (position <= suffix-at)
  out := (interior?
    | true => #WindowInteriorSuffix(links, input, position, key, suffix-at, tail-key, first, attempts)
    | false => #WindowSuffix(links, input, position, key, suffix-at, tail-key, first, attempts)).""")
out = stage / "interior-window"
fragment = out / "fragment.mec"
fragment.write_text(data)
library = lab.parent / "compiler/libraries/mechdeflate"
assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
encoder = out / "encoder.mec"
encoder.write_bytes(assemble((library / "mechdeflate.mec").read_bytes(), fragment.read_bytes())
                    .replace(b"<[u8]>", b"<[u8]:1,_>"))
copy2(root / "window-suffix-monotone/artifact/compiler.mcfg", out / "compiler.mcfg")
with (out / "plan.log").open("w") as log:
    run([lab / "quality-round/row-geometry/plan", encoder, out / "program.mecb"],
        stdout=log, stderr=log, cwd=lab, check=True)
compiler = root / "monotone-window-compiler"
native = out / "native"
with (out / "emit.log").open("w") as log:
    run(["python3", "-B", compiler / "emit.py", out, native, "--driver", compiler / "emit-monotone"],
        stdout=log, stderr=log, cwd=lab, check=True)
allocator = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")
with (out / "link.log").open("w") as log:
    run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
         "fixture-host.o", "fixture-mech.a", native / "program.o", allocator, "-o", out / "worker"],
        stdout=log, stderr=log, cwd=lab, check=True)
print(out / "worker", flush=True)
