import os
import re
from pathlib import Path
import shlex
import subprocess
import sys

checkout = Path(sys.argv[1]).resolve()
stage = Path(__file__).resolve().parent
target = stage.parent / "release-test-target" / "release"
deps = target / "deps"
packaging = stage / "packaging-host-deps" / "target" / "release" / "deps"
env = {key: value for key, value in os.environ.items() if not key.startswith("MECH_")}
env.update(CARGO_PKG_VERSION="0.3.5", CARGO_MANIFEST_DIR=str(checkout / "hosts/gpu"),
           MECH_TEST_COMPACT_LINK_TARGET=str(stage / "regression-link-target"),
           MECH_TEST_COMPACT_SCAN_EXPORT=str(stage / "new-v8-forms"))
common = ["rustc", "+nightly-2026-03-03", "--edition", "2024", "-C", "strip=debuginfo",
          "-L", f"dependency={deps}", "-L", f"dependency={packaging}", "-L", f"dependency={stage}"]
for path in (target / "build").glob("*/out"):
    common += ["-L", f"native={path}"]
externs = {}
# Reuse the actual test library's cached dependencies and feature flags.
library = shlex.split((stage / "isolated-jit-library.command").read_text())
for at, arg in enumerate(library):
    if arg == "--extern":
        name, path = library[at + 1].split("=", 1)
        externs[name] = path
for name, file in {
    "mech_syntax": deps / "libmech_syntax-235f3926eeaaf33c.rlib",
    "mech_runtime": deps / "libmech_runtime-03636a5dc2b3fe01.rlib",
    "mech_build": stage / "libmech_build.rlib",
    "mech_gpu": stage / "libmech_gpu.rlib",
    "mech_stdlib": stage / "libmech_stdlib.rlib",
    "sha2": deps / "libsha2-4c6cfab5afe1bbd3.rlib",
    "tempfile": packaging / "libtempfile-35c23b24b7ac5482.rlib",
}.items():
    externs[name] = str(file)
def imports(names):
    return [arg for name in names for arg in ("--extern", f"{name}={externs[name]}")]
def run(label, command):
    (stage / f"{label}.command").write_text(shlex.join(command) + "\n")
    with (stage / f"{label}.log").open("w") as log:
        code = subprocess.run(command, cwd=checkout, env=env, stdout=log, stderr=log).returncode
    (stage / f"{label}.exit").write_text(f"{code}\n")
    if code:
        print((stage / f"{label}.log").read_text()[-8000:])
        raise SystemExit(code)

shim = stage / "regression-intrinsic-catalog.rs"
shim.write_text("""
pub fn source_native_plan_catalog() -> std::sync::Arc<mech_core::FunctionCatalog> { source_catalog() }
pub fn source_catalog() -> std::sync::Arc<mech_core::FunctionCatalog> {
    static CATALOG: std::sync::OnceLock<std::sync::Arc<mech_core::FunctionCatalog>> = std::sync::OnceLock::new();
    CATALOG.get_or_init(|| {
        let mut catalog=mech_core::FunctionCatalogBuilder::new();
        mech_engine::install_intrinsic_native_plan(&mut catalog).unwrap();
        mech_engine::install_intrinsic_resident(&mut catalog).unwrap();
        mech_engine::install_intrinsic_source(&mut catalog).unwrap();
        std::sync::Arc::new(catalog.build().unwrap())
    }).clone()
}
""")
if "unit" in sys.argv or not Path(externs["mech_stdlib"]).exists():
    run("regression-catalog-build", common + imports(["mech_core", "mech_engine"]) +
        ["--crate-type", "rlib", "--crate-name", "mech_stdlib", str(shim), "-o", externs["mech_stdlib"]])
if "unit" in sys.argv:
    front_flags = [arg for at, value in enumerate(library) if value == "--cfg" for arg in library[at:at + 2]]
    selected = [name for name in externs if name != "mech_gpu"]
    path = stage / "checked-entry-unit-tests"
    run("checked-entry-unit-build", common + front_flags + imports(selected) +
        ["--test", "--crate-name", "mech_gpu", "-C", "opt-level=0", "-C", "codegen-units=32",
         "-Zno-parallel-backend", "hosts/gpu/src/lib.rs", "-o", str(path)])
    run("normal-checked-entry-fresh", [str(path), "compact::checked_entry", "--test-threads=1"])
    run("normal-invocation-fresh", [str(path), "compact_invocation", "--test-threads=1"])
else:
    test_source = (checkout / "hosts/gpu/tests/canonical_artifact_program.rs").read_text()
    helpers = test_source[test_source.index("fn artifacts("):test_source.index("fn reference(")]
    modules = ["compact_checked_collections", "compact_checked_iteration", "compact_checked_countdown", "compact_linked_host", "stored_writer_qualification", "allocation_probe"]
    paths = dict((name, path) for path, name in re.findall(r'#\[path = "([^"]+)"\]\n(?:pub )?mod (\w+);', test_source))
    test = stage / "retained-countdown-tests.rs"
    test.write_text("""
use mech_core::{ManagedMemoryBudget, Value, ValueDataDraft, snapshot::{SnapshotValidationContext, ValueDraft}};
use mech_engine::{CanonicalSourceFrontend, ProgramArtifact, SourceDocumentOutputKind};
use mech_gpu::native_artifact::{NativeProgramExecutionLimits, NativeExecutionLimits};
use mech_syntax::document::{AstNode, DocumentId, DocumentSyntax, ParseConfig, Revision, TextSnapshot, parse_canonical_document};
""" + helpers + "\n".join(
        f'#[path = "{checkout / "hosts/gpu/tests" / paths[module]}"]\nmod {module};'
        for module in modules
    ))
    path = stage / "retained-countdown-tests"
    run("retained-countdown-build", common + imports([
        "mech_core", "mech_engine", "mech_syntax", "mech_gpu", "mech_build", "mech_stdlib",
        "serde_json", "sha2", "tempfile", "miniz_oxide",
    ]) + ["--test", "-O", str(test), "-o", str(path)])
    run("normal-countdown-fresh", [str(path), "compact_checked_countdown::", "--test-threads=1", "--nocapture"])
