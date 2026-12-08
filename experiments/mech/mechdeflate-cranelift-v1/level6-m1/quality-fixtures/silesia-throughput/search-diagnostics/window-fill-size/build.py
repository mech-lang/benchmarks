"""Change the prefill batch while preserving the history and search horizon."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run



PAYLOADS = {"fill-4k": 4096, "fill-8k": 8192, "fill-32k": 32768}


def transform(source, mode):
    size = PAYLOADS[mode]
    old = """  fence := bits/wrapping-add(bits/and(start, 18446744073709535232u64), 16384u64)
  stop := bt-minimum(fence, bits/wrapping-sub(input-length, 4u64))"""
    new = f"  fence := bits/wrapping-add(bits/and(start, {(1 << 64) - size}u64), {size}u64)\n"
    # A probe one byte before start still needs its old short link.
    new += ("  guarded := bt-minimum(fence, bits/wrapping-add(start, 32767u64))\n"
            if mode == "fill-32k" else "  guarded := fence\n")
    new += "  stop := bt-minimum(guarded, bits/wrapping-sub(input-length, 4u64))"
    assert source.count(old) == 1
    return source.replace(old,new)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=tuple(PAYLOADS))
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
