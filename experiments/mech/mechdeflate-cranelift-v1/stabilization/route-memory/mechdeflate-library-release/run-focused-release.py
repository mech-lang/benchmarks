"""Run existing selected tests against the locked optimized CLI dependency graph.

The crate arguments come from Cargo's completed release fingerprints. This
reuses the already optimized full-catalog dependencies and enables the test
driver's process helper explicitly.
"""
from pathlib import Path
import json
import os
import shlex
import subprocess
import sys

mode, source, target, checks, scratch = sys.argv[1:]
source, target, checks, scratch = map(lambda a: Path(a).resolve(), (source, target, checks, scratch))
fingerprints = target / ".fingerprint"
deps = target / "deps"
gpu_bin = "mech-gpu-7bc11dcf2ec86e4a"
build_bin = "mech-build-489161735bddcf0e"
gpu = json.loads((fingerprints / gpu_bin / "lib-mech_gpu.json").read_bytes())
build = json.loads((fingerprints / build_bin / "lib-mech_build.json").read_bytes())

def library(name, directory):
    suffix = directory.rsplit("-", maxsplit=1)[1]
    return deps / f"lib{name}-{suffix}.rlib"

def resources(record):
    found = {}
    for _, name, _, fp in record["deps"]:
        if name == "build_script_build":
            continue
        key = fp.to_bytes(8, "little").hex()
        matches = [p for p in fingerprints.glob(f"*/lib-{name}") if p.read_text().strip() == key]
        assert len(matches) == 1, (name, matches)
        found[name] = library(name, matches[0].parent.name)
        assert found[name].is_file(), found[name]
    return found

def run(label, command, env):
    (checks / f"{label}.command").write_text(shlex.join(map(str, command)) + "\n")
    with (checks / f"{label}.log").open("w") as log:
        rc = subprocess.run(command, cwd=source, env=env, stdout=log, stderr=log).returncode
    (checks / f"{label}.exit").write_text(f"{rc}\n")
    print(label, rc, flush=True)
    if rc:
        raise SystemExit(rc)

def externs(names):
    return [option for name, path in names.items() for option in ("--extern", f"{name}={path}")]

def cfgs(features):
    return [option for f in features for option in ("--cfg", f'feature="{f}"')]

def env_for(crate):
    env = os.environ.copy()
    env.pop("MECH_INLINE_OWNER_RECORDS", None)
    env["CARGO_PKG_VERSION"] = "0.3.5"
    env["CARGO_MANIFEST_DIR"] = str(crate)
    env["MECH_TEST_COMPACT_LINK_TARGET"] = str(target.parent.parent / "v7-link-target")
    return env

common = ["rustc", "+nightly-2026-03-03", "--edition", "2024", "-O", "-D", "warnings", "-L", f"dependency={deps}"]
for path in (target / "build").glob("*/out"):
    common.extend(("-L", f"native={path}"))
compiled = resources(gpu)
dev = {
    "mech_syntax": library("mech_syntax", "mech-syntax-54e347b3c04e06f9"),
    "mech_stdlib": library("mech_stdlib", "mech-stdlib-b08cb7c9a52ca67f"),
    "tempfile": library("tempfile", "tempfile-64250d116b5fab66"),
}
if mode == "integration":
    build_deps = resources(build)
    build_deps["nix"] = library("nix", "nix-2bd4f9f03c99e1de")
    super_build = scratch / "libmech_build.rlib"
    run("direct-build-test-helper", [*common, "--crate-name", "mech_build",
        "--crate-type", "rlib", "-C", "metadata=supervised_mech_build_library_check",
        *cfgs([*json.loads(build["features"]), "process-supervision"]),
        *externs(build_deps), "src/build/src/lib.rs", "-o", super_build], env_for(source / "src/build"))
    test = scratch / "canonical-artifact-program-focused"
    extra = {**dev, "mech_build": super_build, "mech_gpu": library("mech_gpu", gpu_bin)}
    env = env_for(source / "hosts/gpu")
    run("direct-integration-build", [*common, "--test", "--crate-name", "canonical_artifact_program",
        *cfgs(["canonical-native-program"]), *externs(compiled | extra),
        "hosts/gpu/tests/canonical_artifact_program.rs", "-o", test], env)
    run("direct-admission", [test, "compact_checked_countdown::library_refuses_multiple_checked_tails",
        "--exact", "--nocapture"], env)
    run("direct-countdown-refusal", [test, "compact_checked_countdown::refuses_uncertified_countdown_and_changing_loans",
        "--exact", "--nocapture"], env)
else:
    dev["mech_build"] = library("mech_build", build_bin)
    test = scratch / "mech-gpu-focused-units"
    env = env_for(source / "hosts/gpu")
    features = set(json.loads(gpu["features"])) - {
        "runtime-host", "canonical-native-program-host", "canonical-native-program-host-runtime"
    }
    run("direct-unit-build", [*common, "--test", "--crate-name", "mech_gpu",
        *cfgs(sorted(features)), *externs(compiled | dev),
        "hosts/gpu/src/lib.rs", "-o", test], env)
    run("direct-checked-entry", [test, "checked_entry", "--test-threads=1", "--nocapture"], env)
    run("direct-public-invocation", [test, "compact_invocation", "--test-threads=1", "--nocapture"], env)
