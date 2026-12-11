#!/usr/bin/env python3
"""Compile the checked selection unit and real Cranelift deps outside Cargo."""
from pathlib import Path
import re
import shlex
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "regression-harness"))
from importlib.util import module_from_spec, spec_from_file_location

spec = spec_from_file_location("regression_artifacts", HERE.parent / "regression-harness/run-regressions.py")
artifacts = module_from_spec(spec)
spec.loader.exec_module(artifacts)
if len(sys.argv) != 4:
    raise SystemExit("Usage: replay.py compiler-checkout cargo-artifacts.jsonl fresh-results")
repo, messages, out = (Path(arg).resolve() for arg in sys.argv[1:])
out.mkdir()
catalog, _ = artifacts.load_artifacts(messages)
native = repo / "hosts/gpu/src/native_artifact"
checked = native / "program/compact/checked_entry"
contract = native / "program/compact_invocation"
# The integrated production ledger depends on the real owner, row and phase
# modules. Exercise its actual test crate using the standard build catalog.
if (checked / "production_phase_packet.rs").is_file():
    runner = HERE.parent / "regression-harness/run-regressions.py"
    subprocess.run([sys.executable, "-B", runner, repo, out / "unit",
                    "--artifacts", messages, "--suite", "unit"], check=True)
    command = [str(out / "unit/checked-entry-unit-tests"),
               "compact::checked_entry::resources::", "compact::checked_entry::selected_loop::",
               "--test-threads=1"]
    (out / "selected.command").write_text(shlex.join(command) + "\n")
    with (out / "selected.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    results = (out / "selected.log").read_text()
    for name in ("phase_budget_is_applied_once_per_certified_ancestor_activation",
                 "rejects_incomplete_loop_and_operation_certificates"):
        if name + " ... ok" not in results:
            raise SystemExit(f"Missing selected-work regression {name}")
    print(results)
    sys.exit(0)

partial = (checked / "resources.rs").read_text()
partial = re.sub(r'#\[cfg\(test\)\]\n#\[path = "selected_tests\.rs"\]\nmod \w+;\n', "", partial)
for name in ["production_resources.rs", "resource_tests.rs"]:
    partial = partial.replace(f'path = "{name}"', f'path = "{checked}/{name}"')
(out / "resources.rs").write_text(partial)
work = (contract / "production_work.rs").read_text()
work = work[work.index("const NODE_BYTES:"):work.index("#[derive(Clone, Copy)]\npub(super) struct ProductionWork")]
wrapper = (contract / "contract.rs").read_text().split("pub(crate) fn wrapper_work", 1)[1].split("\n#[repr", 1)[0]
work += "\nfn wrapper_work" + wrapper
callee = (native / "program/compact/inlining.rs").read_text().split("pub(super) fn module_callee")[1].split("\nimpl Inline")[0]
stack = (native / "compiler/mod.rs").read_text().split("pub(in crate::native_artifact) fn compiled_stack_bytes")[1].split("\n#[cfg(test)]")[0]
source = f'''
#![allow(dead_code)]
pub mod native_artifact {{
    #[derive(Clone, Copy, Debug)]
    pub enum NativeCompileError {{ InvalidPlan {{ reason: &'static str }}, StackMetadata {{ reason: &'static str }} }}
    #[derive(Clone, Copy)]
    pub enum CompactPortKind {{ U8 = 5 }}
    impl CompactPortKind {{ pub fn element_bytes(self) -> Option<usize> {{ Some(1) }} }}
    pub mod compiler {{
        use super::NativeCompileError;
        use cranelift_codegen::isa::unwind::UnwindInst;
        pub(in crate::native_artifact) fn compiled_stack_bytes{stack}
    }}
    pub mod program {{
        pub mod prepare {{
            pub mod collection_progress {{
                #[derive(Clone, Copy, Debug)]
                pub struct CollectionProgress {{ pub iteration: u32, pub initialize: u32, pub header: u32, pub body: u32, pub latch: u32, pub exit: u32 }}
            }}
        }}
        pub mod compact_invocation {{
            pub mod production_work {{
                {work}
                #[path = "{contract}/production_work_builder.rs"]
                mod builder;
                pub(in crate::native_artifact::program) use builder::{{Expr, WorkDag}};
            }}
        }}
        pub mod compact {{
            pub mod inlining {{
                use cranelift_codegen::ir::{{ExternalName, FuncRef, Function}};
                use cranelift_module::FuncId;
                pub(super) fn module_callee{callee}
            }}
            pub mod checked_entry {{
                use crate::native_artifact::NativeCompileError;
                pub(super) fn invalid(reason: &'static str) -> NativeCompileError {{
                    NativeCompileError::InvalidPlan {{ reason }}
                }}
                #[path = "{checked}/provenance.rs"]
                mod provenance;
                #[path = "{checked}/selected_loop.rs"]
                mod selected_loop;
                #[path = "{checked}/loop_regions.rs"]
                mod loop_regions;
                #[path = "{out}/resources.rs"]
                mod resources;
            }}
        }}
    }}
}}
'''
(out / "harness.rs").write_text(source)
names = (
    "cranelift_codegen", "cranelift_frontend", "cranelift_jit", "cranelift_module",
    "cranelift_native", "cranelift_object", "serde", "serde_json",
)
rlibs = {name: artifacts.select(catalog, name) for name in names}
cmd = [
    "rustc", "+nightly-2026-03-03", "--edition=2024", "--test", str(out / "harness.rs"),
    "-o", str(out / "work-tests"),
]
for dep in sorted({file.parent for file in rlibs.values()}):
    cmd += ["-L", f"dependency={dep}"]
for name, rlib in rlibs.items():
    cmd += ["--extern", f"{name}={rlib}"]
(out / "build.command").write_text(shlex.join(cmd) + "\n")
subprocess.run(cmd, check=True)
subprocess.run([str(out / "work-tests")], check=True)
