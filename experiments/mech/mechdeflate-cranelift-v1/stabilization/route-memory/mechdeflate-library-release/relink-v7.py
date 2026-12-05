"""Relink the historical four v7 modules with the candidate runtime only."""
from hashlib import sha256
from pathlib import Path
import json
import os
import shutil
import struct
import subprocess
import sys

workspace, baseline, prior_v5, cache, scratch = map(lambda p: Path(p).resolve(), sys.argv[1:])
scratch.mkdir(exist_ok=True)
support = workspace / "hosts/gpu/tests/support"
modules = (
    "countdown_direct", "countdown_conditional", "countdown_continuing", "countdown_literal",
)
runtime = """
[package]
name = "retained-countdown-library-check"
version = "0.0.0"
edition = "2024"
publish = false

[workspace]

[dependencies]
mech_core = { package = "mech-core", path = "@WORKSPACE@/src/core", default-features = false }
mech_gpu = { package = "mech-gpu", path = "@WORKSPACE@/hosts/gpu", default-features = false, features = ["canonical-native-program-runtime"] }

[patch.crates-io]
mech-core = { path = "@WORKSPACE@/src/core" }
mech-gpu = { path = "@WORKSPACE@/hosts/gpu" }
mech-syntax = { path = "@WORKSPACE@/src/syntax" }
""".replace("@WORKSPACE@", workspace.as_posix())

C = "CompactInput::"
programs = {
    "countdown_direct": [
        ("normal", f"&[{C}u64_row(&[7,2]), {C}u64(2)], 27, 9, &[(8,16)]"),
        ("normal", f"&[{C}u64_row(&[]), {C}u64(2)], 0, 3, &[(8,0)]"),
        ("normal", f"&[{C}u64_row(&[7,2]), {C}u64(0)], 9, 3, &[(8,16)]"),
        ("preflight_overflow", f"&[{C}u64_row(&[7,2]), {C}u64(u64::MAX)]"),
        ("later_denial", f"&[{C}u64_row(&[0,1,2,3,4]), {C}u64(4)], 23"),
    ],
    "countdown_conditional": [
        ("normal", f"&[{C}u64_row(&[0,4,5]), {C}u64(3), {C}bool(true)], 12, 16, &[(8,24)]"),
        ("normal", f"&[{C}u64_row(&[0,4,5]), {C}u64(3), {C}bool(false)], 4, 16, &[(8,24)]"),
    ],
    "countdown_continuing": [
        ("normal", f"&[{C}u32_row(&[1,2])], 8, 21, &[(4,8),(8,16)]"),
        ("normal", f"&[{C}u32_row(&[])], 0, 1, &[(4,0),(8,0)]"),
    ],
    "countdown_literal": [
        ("normal", f"&[{C}u16_row(&[1,2]), {C}bool(true)], 2, 6, &[(2,4)]"),
        ("arithmetic_underflow", f"&[{C}u16_row(&[1,2]), {C}bool(false)], 24, 6, 4"),
    ],
}
expected = [
    ["input", "remaining"], ["input", "remaining", "improve"], ["input"], ["input", "stop"],
]

def digest(data):
    return sha256(data).hexdigest()

def invoke(project, *args):
    command = ("cargo", "+nightly-2026-03-03", *args)
    print("command", command, flush=True)
    env = dict(os.environ, CARGO_BUILD_JOBS="1", RUSTFLAGS="-D warnings")
    env.pop("MECH_INLINE_OWNER_RECORDS", None)
    env.pop("CARGO_TARGET_AARCH64_APPLE_DARWIN_RUNNER", None)
    result = subprocess.run(command, cwd=project, env=env, capture_output=True)
    if result.returncode:
        sys.stderr.buffer.write(result.stdout + result.stderr)
        raise SystemExit(result.returncode)
    return result.stdout

receipts = json.loads((prior_v5 / "receipts.json").read_text())["artifacts_sha256"]
for form in ("source", "bytecode"):
    project = scratch / form
    (project / "src").mkdir(parents=True, exist_ok=True)
    (project / "Cargo.toml").write_text(runtime)
    shutil.copy(workspace / "Cargo.lock", project / "Cargo.lock")
    for part in ("compact_module_binding.rs", "compact_backing_probe.rs"):
        shutil.copy(support / part, project / "src" / part)
    (project / "build.rs").write_text('''fn main() {
    for name in ["countdown_direct", "countdown_conditional", "countdown_continuing", "countdown_literal", "map64"] {
        let object = std::path::PathBuf::from(format!("{name}.o"));
        println!("cargo:rerun-if-changed={}", object.display());
        println!("cargo:rustc-link-arg={}", object.canonicalize().unwrap().display());
    }
}''')
    calls = []
    for name, roles in zip(modules, expected):
        base = baseline / form / name
        receipt = json.loads(base.with_suffix(".json").read_text())
        raw = base.with_suffix(".o").read_bytes()
        bytecode = base.with_suffix(".mbc").read_bytes()
        assert digest(raw) == receipt["object"]
        assert digest(bytecode) == receipt["bytecode"]
        _, offset, width, _ = struct.unpack_from("<QQQQ", bytecode, 64 + 9 * 32)
        inputs = json.loads(bytecode[offset:offset + width])
        assert [bytes.fromhex(x["name"].removeprefix("mech-source-input-")).decode() for x in inputs] == roles
        begin = raw.index(b"MCCTRT07")
        loops, builders = struct.unpack_from("<QQ", raw, begin + 136)
        end = 176 + loops * 64 + builders * 32
        assert digest(raw[begin:begin + end + (len(roles) + 1) * 56]) == receipt["contract"]
        words = list(struct.unpack_from(f"<{(end - 136) // 8}Q", raw, begin + 136))
        name_expr = f"bind!(mech_compact_{name}_v1)"
        for function, arguments in programs[name]:
            if function == "normal":
                calls.append(f'{function}({name_expr}, "{name}", {arguments}, &{words});')
            elif function == "preflight_overflow":
                calls.append(f"{function}({name_expr}, {arguments});")
            else:
                calls.append(f"{function}({name_expr}, {arguments}, &{words});")
        (project / f"{name}.o").write_bytes(raw)
        print(f"original form={form} module={name} sha256={digest(raw)}", flush=True)
    key = f"artifacts/candidate-v5/{form}/map64.o"
    row = (prior_v5 / key).read_bytes()
    assert digest(row) == receipts[key]
    (project / "map64.o").write_bytes(row)
    print(f"original form={form} module=map64 sha256={digest(row)}", flush=True)
    driver = (support / "compact_checked_countdown_driver.rs").read_text()
    (project / "src/main.rs").write_text(driver + "\nfn linked_cases() {\n" + "\n".join(calls) + "\n}\n")
    invoke(project, "metadata", "--format-version", "1", "--offline")
    log = invoke(project, "build", "--offline", "--locked", "--release", "--bin",
                 "retained-countdown-library-check", "--target-dir", cache, "--message-format=json-render-diagnostics")
    artifacts = [json.loads(row) for row in log.splitlines()]
    artifacts = [row for row in artifacts if row["reason"] == "compiler-artifact"]
    assert all(row["target"]["name"] != "mech_syntax" and not row["target"]["name"].startswith("cranelift_") for row in artifacts)
    runtime_artifact = next(row for row in artifacts if row["target"]["name"] == "mech_gpu")
    features = set(runtime_artifact["features"])
    assert "canonical-native-program-runtime" in features
    assert features.isdisjoint({"canonical-native", "canonical-native-program"})
    print(f"{form} runtime_features={sorted(features)}", flush=True)
    rlib = next(Path(f) for f in runtime_artifact["filenames"] if f.endswith(".rlib"))
    host = next(Path(row["executable"]) for row in artifacts if row.get("executable"))
    print(f"{form} runtime_sha256={digest(rlib.read_bytes())} host_sha256={digest(host.read_bytes())}", flush=True)
    subprocess.run([host], check=True)
