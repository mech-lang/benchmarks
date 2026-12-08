"""Build and run the existing checked-region tests with cached dependencies."""

from pathlib import Path
from runpy import run_path
from shutil import copytree
from subprocess import run
import json
import os

stage = Path(__file__).resolve().parent
target = (stage.parent.parent.parent / "target/release").resolve()
tree = stage / "test-tree"
host = tree / "hosts/gpu"
for name in ("src", "tests"):
    copytree(stage / name, host / name, dirs_exist_ok=True)
shared = tree / "libraries/mechdeflate/mechdeflate.mec"
shared.parent.mkdir(parents=True, exist_ok=True)
revision = (stage / "source-revision.txt").read_text().strip()
with shared.open("wb") as output:
    run(["git", "-C", stage.parent.parent.parent / "compiler", "show",
         f"{revision}:libraries/mechdeflate/mechdeflate.mec"], stdout=output, check=True)
provider = host / "src/compute_provider.rs"
source = provider.read_text()
# The cached engine lacks a mixed-source API used by one unrelated test.
# Keep that test outside this isolated checked-region compilation.
test = "    #[test]\n    fn alphabetic_section_ordinals_bind_the_configured_compute_host()"
assert source.count(test) == 1
provider.write_text(source.replace(test, "    #[cfg(any())]\n" + test))
fingerprints = target / ".fingerprint"
settings = json.loads((fingerprints / "mech-gpu-4dc5beea81bb8650/lib-mech_gpu.json").read_text())
tests = json.loads((fingerprints / "mech-gpu-82903bb8e2e36806/test-lib-mech_gpu.json").read_text())
dependency = run_path(str(stage / "build-gpu.py"))["release_dependency"]
binary = stage / "checked-region-tests"
arguments = [
    "rustc", "--crate-name", "mech_gpu", "--edition", "2024", "--test",
    "-C", "opt-level=1", "-C", "debuginfo=0",
    "-L", f"dependency={target / 'deps'}", *settings["rustflags"],
]
for feature in json.loads(settings["features"]):
    arguments.extend(("--cfg", f'feature="{feature}"'))
archives = {name: dependency(target, name, expected) for _, name, _, expected in settings["deps"]}
for _, name, _, expected in tests["deps"]:
    if name in ("mech_build", "tempfile"):
        archives[name] = dependency(target, name, expected)
# The cached dev fingerprint predates the engine rebuilt for this worker.
# Use syntax and the standard library that belong to the emitted worker.
engine = archives["mech_engine"].stem.removeprefix("libmech_engine-")
engine_data = json.loads((fingerprints / f"mech-engine-{engine}/lib-mech_engine.json").read_text())
syntax, = [expected for _, name, _, expected in engine_data["deps"] if name == "mech_syntax"]
archives["mech_syntax"] = dependency(target, "mech_syntax", syntax)
archives["mech_stdlib"] = target / "deps/libmech_stdlib-2aeb94014faf981f.rlib"
for name, archive in archives.items():
    arguments.extend(("--extern", f"{name}={archive}"))
arguments.extend((str(host / "src/lib.rs"), "-o", str(binary)))
env = {**os.environ, "CARGO_PKG_VERSION": "0.3.5", "CARGO_MANIFEST_DIR": str(host)}
dep_info = (target / "deps/mech_gpu-4dc5beea81bb8650.d").read_text()
for line in dep_info.splitlines():
    if line.startswith("# env-dep:MECH_INLINE_OWNER_RECORDS="):
        env["MECH_INLINE_OWNER_RECORDS"] = line.removeprefix("# env-dep:MECH_INLINE_OWNER_RECORDS=")
        break
else:
    env.pop("MECH_INLINE_OWNER_RECORDS", None)

(stage / "tests.command.json").write_text(json.dumps(arguments, indent=2) + "\n")
with (stage / "tests-build.log").open("w") as log:
    run(arguments, env=env, cwd=stage, stdout=log, stderr=log, check=True)
with (stage / "tests.log").open("w") as log:
    run([binary, "checked_traversals::tests", "--test-threads=1"], cwd=stage,
        stdout=log, stderr=log, check=True)
print((stage / "tests.log").read_text(), end="")
