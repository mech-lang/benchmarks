"""Rebuild the patched Cranelift family and isolated Mech native compiler."""

from argparse import ArgumentParser
import json
import os
from pathlib import Path
from runpy import run_path
import subprocess
import tomllib


CRATES = (
    ("cranelift-codegen", "69dc5271a10a4bb7"),
    ("cranelift-frontend", "f4a0839b7b63fc53"),
    ("cranelift-module", "a0da79c3f985c8ed"),
    ("cranelift-native", "2e178771282529a9"),
    ("cranelift-object", "f703c2ba3a269be4"),
    ("cranelift-jit", "6714050e6432c84c"),
)


def compile_crate(name, suffix, target, repo, stage, out, rebuilt, release_dependency):
    crate = name.replace("-", "_")
    dep_info = target / f"deps/{crate}-{suffix}.d"
    first, *lines = dep_info.read_text().splitlines()
    original = Path(first.split(": ", 1)[1].split()[0])
    source = (stage / "cranelift-codegen/src/lib.rs") if crate == "cranelift_codegen" else repo / original
    assert source.is_file()
    manifest = source.parents[1] / "Cargo.toml"
    package = tomllib.loads(manifest.read_text())["package"]
    entry = target / f".fingerprint/{name}-{suffix}/lib-{crate}.json"
    pinned = json.loads(entry.read_text())
    binary = out / f"lib{crate}.rlib"
    argv = ["rustc", "--crate-name", crate, "--edition", package["edition"], "--crate-type", "rlib",
            "-C", "opt-level=3", "-C", "debuginfo=0", "-C", "metadata=call_path_mirrors",
            "-L", f"dependency={out}", "-L", f"dependency={target / 'deps'}", *pinned["rustflags"]]
    for feature in json.loads(pinned["features"]):
        argv.extend(("--cfg", f'feature="{feature}"'))
    if crate == "cranelift_codegen":
        argv.extend(("--cfg", 'feature="arm64"'))
    for _, dependency, _, fingerprint in pinned["deps"]:
        if dependency == "build_script_build":
            continue
        archive = rebuilt.get(dependency) or release_dependency(target, dependency, fingerprint)
        argv.extend(("--extern", f"{dependency}={archive}"))
    env = {**os.environ, "CARGO_PKG_VERSION": package["version"], "CARGO_MANIFEST_DIR": str(manifest.parent)}
    for line in lines:
        if line.startswith("# env-dep:") and "=" in line:
            key, value = line.removeprefix("# env-dep:").split("=", 1)
            env[key] = value
    argv.extend((str(source), "-o", str(binary)))
    binary.with_suffix(".command.json").write_text(json.dumps(argv, indent=2) + "\n")
    print("Building", crate, flush=True)
    subprocess.run(argv, cwd=repo, env=env, check=True)
    rebuilt[crate] = binary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--driver", action="store_true", help="Link only the already compiled driver")
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    home = lab.parent
    repo = home / "compiler"
    target = home / "target/release"
    out = stage / "backend"
    out.mkdir(exist_ok=True)
    monotone = root / "monotone-window-compiler"
    pinned_dependency = run_path(str(monotone / "build-gpu.py"))["release_dependency"]
    fingerprints = {}
    for marker in (target / ".fingerprint").glob("*/lib-*"):
        if marker.suffix == ".json":
            continue
        name = marker.name.removeprefix("lib-")
        suffix = marker.parent.name.rsplit("-", 1)[1]
        library = target / f"deps/lib{name}-{suffix}.rlib"
        if library.is_file():
            fingerprints.setdefault(marker.read_text().strip(), set()).add(library)

    def release_dependency(target, name, fingerprint):
        try:
            return pinned_dependency(target, name, fingerprint)
        except ValueError:
            matches = fingerprints.get(fingerprint.to_bytes(8, "little").hex(), set())
            if len(matches) == 1:
                return next(iter(matches))
            raise
    rebuilt = {}
    if not args.driver:
        for crate, suffix in CRATES:
            compile_crate(crate, suffix, target, repo, stage, out, rebuilt, release_dependency)
    gpu = out / "libmech_gpu_mirror.rlib"
    if not args.driver:
        path = monotone / "libmech_gpu_monotone.command.json"
        original = json.loads(path.read_text())
        command = [*original[:-3], "-L", f"dependency={out}", str(stage / "gpu/lib.rs"), "-o", str(gpu)]
        for index, arg in enumerate(command):
            name, separator, _ = arg.partition("=")
            if separator and name in rebuilt:
                command[index] = f"{name}={rebuilt[name]}"
        gpu.with_suffix(".command.json").write_text(json.dumps(command, indent=2) + "\n")
        env = {**os.environ, "CARGO_PKG_VERSION": "0.3.5"}
        dep_info = target / "deps/mech_gpu-4dc5beea81bb8650.d"
        key = "# env-dep:MECH_INLINE_OWNER_RECORDS="
        for line in dep_info.read_text().splitlines():
            if line.startswith(key):
                env["MECH_INLINE_OWNER_RECORDS"] = line.removeprefix(key)
                break
        else:
            env.pop("MECH_INLINE_OWNER_RECORDS", None)
        print("Building mech_gpu", flush=True)
        subprocess.run(command, cwd=stage, env=env, check=True)

    deps = target / "deps"
    argv = ["rustc", "--edition", "2024", "-C", "debuginfo=0", "-L", f"dependency={out}",
            "-L", f"dependency={deps}", "--extern", f"mech_gpu={gpu}",
            "--extern", f"mech_engine={deps / 'libmech_engine-6c8f092ae7b2892c.rlib'}",
            "--extern", f"mech_stdlib={deps / 'libmech_stdlib-2aeb94014faf981f.rlib'}",
            str(monotone / "emit.rs"), "-o", str(stage / "emit-mirror")]
    print("Linking emit-mirror", flush=True)
    subprocess.run(argv, cwd=stage, check=True)


if __name__ == "__main__":
    main()
