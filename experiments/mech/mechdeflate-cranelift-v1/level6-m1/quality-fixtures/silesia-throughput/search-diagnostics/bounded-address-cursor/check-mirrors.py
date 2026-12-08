"""Run the existing spill-cache ABI witness against the isolated compiler."""

from pathlib import Path
import json
from subprocess import run


stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
backend = stage / "backend"
deps = lab.parent / "target/release/deps"
original = lab.parent / "compiler/hosts/gpu/src/native_artifact/program/codegen/fp_spill_tests.rs"
source = original.read_text()
jit = """fn jit(options: &[(&str, &str)]) -> JITModule {
    use cranelift_codegen::settings::{self, Configurable};
    let mut flags = settings::builder();
    for &(key, value) in options {
        flags.set(key, value).unwrap();
    }
    flags.set("use_colocated_libcalls", "false").unwrap();
    flags.set("is_pic", "false").unwrap();
    let isa = cranelift_native::builder().unwrap().finish(settings::Flags::new(flags)).unwrap();
    let builder = cranelift_jit::JITBuilder::with_isa(isa, cranelift_module::default_libcall_names());
    JITModule::new(builder)
}

"""
assert source.count("const SALT:") == 1
source = source.replace("const SALT:", jit + "const SALT:")
before = '''                let mut module = crate::native_artifact::codegen::backend::jit(&[
                    ("opt_level", opt),
                    ("regalloc_checker", "true"),
                ])
                .unwrap();'''
after = '''                let mut module = jit(&[("opt_level", opt), ("regalloc_checker", "true")]);'''
assert source.count(before) == 1
source = source.replace(before, after)
source = source.replace("if shape.call || shape.integers == 4 {", "if shape.integers == 4 {")
source = source.replace("    let mut changed = 0;", "    let mut changed = 0;\n    let mut changed_with_calls = 0;")
source = source.replace("                        changed += 1;", "                        changed += 1;\n                        changed_with_calls += usize::from(shape.call);")
source = source.replace("assert_eq!(exact_fallbacks, 80);", "assert_eq!(exact_fallbacks, 40);")
source = source.replace('changed bodies: {changed}; exact fallbacks:',
                        'changed bodies: {changed}; changed with calls: {changed_with_calls}; exact fallbacks:')
path = stage / "mirror-witness.rs"
path.write_text(source + (stage / "call-path-witness.rs.in").read_text())

pinned = json.loads((root / "monotone-window-compiler/libmech_gpu_monotone.command.json").read_text())
serde = next(arg for arg in pinned if arg.startswith("serde_json="))
names = ("cranelift_codegen", "cranelift_frontend", "cranelift_jit", "cranelift_module", "cranelift_native")
args = ["rustc", "--edition", "2024", "--test", "-C", "opt-level=1",
        "-L", f"dependency={backend}", "-L", f"dependency={deps}", "--extern", serde]
for name in names:
    args.extend(("--extern", f"{name}={backend / f'lib{name}.rlib'}"))
test = stage / "mirror-witness"
run([*args, path, "-o", test], check=True)
run([test, "--test-threads=1", "--nocapture"], check=True)
