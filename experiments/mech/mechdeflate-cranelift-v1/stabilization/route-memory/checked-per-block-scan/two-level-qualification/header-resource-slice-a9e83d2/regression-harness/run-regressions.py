"""Build the retained isolated harnesses against the standard release catalog."""

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
PIN = "+nightly-2026-03-03"
STANDARD = [
    "cargo", PIN, "build", "--release", "--locked", "--offline", "-p", "mech",
    "--no-default-features", "--features", "full_compiler,cranelift_build",
    "--bin", "mech", "--message-format=json",
]
RUSTC = ["rustc", PIN, "--edition", "2024", "-C", "strip=debuginfo"]


def load_artifacts(path):
    libraries = {}
    native = set()
    for line in path.read_text().splitlines():
        message = json.loads(line)
        if message["reason"] == "build-script-executed":
            native.update(message["linked_paths"])
        if message["reason"] != "compiler-artifact":
            continue
        for name in message["filenames"]:
            file = Path(name)
            if file.suffix != ".rlib":
                continue
            crate = message["target"]["name"]
            features = message["features"]
            libraries.setdefault(crate, []).append((features, file, message.get('package_id', '')))
    return libraries, native


def select(catalog, crate, required=(), release=None):
    candidates = sorted(
        (len(features), str(path), path) for features, path, package in catalog.get(crate, ())
        if set(required).issubset(features) and path.is_file()
        and (release is None or package.rsplit("@", 1)[-1].startswith(release + "."))
    )
    if not candidates:
        raise SystemExit(f"standard build did not supply {crate}")
    return candidates[-1][2]


def render(source, output, checkout):
    text = (HERE / source).read_text()
    text = re.sub(r'"\$MECH/([^"]+)"', lambda m: json.dumps(str(checkout / m[1])), text)
    target = output / source
    target.write_text(text)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--artifacts", type=Path, help="Cargo JSON output from the standard build")
    parser.add_argument("--link-target", type=Path, help="reuse an offline C11 regression Cargo target")
    parser.add_argument("--suite", choices=("focused", "unit", "linked", "packaging", "all"), default="all")
    args = parser.parse_args()
    checkout = args.checkout.resolve()
    output = args.output.resolve()
    output.mkdir()
    env = {name: value for name, value in os.environ.items() if not name.startswith("MECH_")}
    env.update(
        CARGO_BUILD_JOBS="1",
        CARGO_PKG_VERSION="0.3.5",
        CARGO_MANIFEST_DIR=str(checkout / "hosts/gpu"),
        MECH_TEST_COMPACT_LINK_TARGET=str(args.link_target.resolve() if args.link_target else output / "link-target"),
        MECH_TEST_COMPACT_SCAN_EXPORT=str(output / "v8-forms"),
    )
    with (output / "compiler.revision").open("w") as dest:
        subprocess.run(["git", "show", "-s", "--format=%H %T", "HEAD"], cwd=checkout,
                       stdout=dest, check=True)

    def run(label, command, stdout=None, **extra_env):
        (output / (label + ".command")).write_text(shlex.join(map(str, command)) + "\n")
        with (output / (label + ".log")).open("w") as log:
            result = subprocess.run(command, cwd=checkout, env=env | extra_env,
                                    stdout=stdout or log, stderr=log)
        (output / (label + ".exit")).write_text(f"{result.returncode}\n")
        if result.returncode:
            raise SystemExit(f"{label} exited {result.returncode}. See {output / (label + '.log')}")

    artifact_messages = args.artifacts
    if artifact_messages is None:
        artifact_messages = output / "cargo-artifacts.jsonl"
        with artifact_messages.open("w") as dest:
            run("compiler-build", STANDARD, stdout=dest)
    catalog, native = load_artifacts(artifact_messages)
    gpu = select(catalog, "mech_gpu", ["canonical-native-program-host"])
    link = output / "libmech_gpu.rlib"
    try:
        os.link(gpu, link)
    except OSError:
        shutil.copyfile(gpu, link)
    dep_paths = sorted({path.parent for entries in catalog.values() for _, path, _ in entries})
    common = RUSTC + [
        flag for path in [output, *dep_paths] for flag in ("-L", f"dependency={path}")
    ] + [flag for path in sorted(native) for flag in ("-L", path)]
    crates = {"mech_gpu": link}

    def externs(*names, sha2_release=None):
        result = []
        for name in names:
            if name == "sha2" and sha2_release is not None:
                file = select(catalog, name, release=sha2_release)
            else:
                if name not in crates:
                    crates[name] = select(catalog, name)
                file = crates[name]
            result += ["--extern", f"{name}={file}"]
        return result

    def build(label, source, names, options=(), sha2_release=None, **extra_env):
        binary = output / label
        run(label + "-build", common + externs(*names, sha2_release=sha2_release) + ["--test", *options,
              render(source, output, checkout), "-o", binary], **extra_env)
        return binary

    inputs = ("mech_core", "mech_engine", "mech_syntax")
    binaries = []
    if args.suite in ("focused", "all"):
        binary = build("jit-proof-tests", "jit-proof-tests.rs",
                       inputs + ("mech_gpu", "serde_json"))
        run("focused", [binary, "--nocapture", "--test-threads=1"])
        binaries.append(binary)
    if args.suite in ("linked", "unit", "all"):
        shim = render("regression-intrinsic-catalog.rs", output, checkout)
        crates["mech_stdlib"] = output / "libmech_stdlib.rlib"
        run("intrinsic-catalog-build", common + externs("mech_core", "mech_engine") +
            ["--crate-type", "rlib", "--crate-name", "mech_stdlib", shim, "-o", crates["mech_stdlib"]])
    if args.suite in ("linked", "all"):
        binary = build("retained-countdown-tests", "retained-countdown-tests.rs",
                       inputs + ("mech_gpu", "mech_build", "mech_stdlib", "serde_json", "sha2",
                                 "tempfile", "miniz_oxide"), ["-O"])
        run("linked", [binary, "compact_checked_countdown::", "--nocapture", "--test-threads=1"])
        binaries.append(binary)
    if args.suite in ("unit", "all"):
        features = ('feature="aot"', 'feature="jit"', 'feature="canonical-native-runtime"', 'feature="canonical-native"', 'feature="canonical-native-program-runtime"', 'feature="canonical-native-program"')
        names = ('arrayvec', 'mech_compute', 'grapheme', 'cranelift_jit', 'sha2', 'serde_json', 'cranelift_frontend', 'toml_edit', 'serde', 'mech_core', 'cranelift_native', 'miniz_oxide', 'hashbrown', 'cranelift_object', 'wide', 'cranelift_codegen', 'mech_engine', 'cranelift_module', 'web_time', 'libloading', 'mech_syntax', 'mech_runtime', 'mech_build', 'mech_stdlib', 'tempfile')
        binary = output / "checked-entry-unit-tests"
        cfg = [flag for feature in features for flag in ("--cfg", feature)]
        run("checked-entry-unit-build", common + cfg + externs(*names, sha2_release="0.11") +
            ["--test", "--crate-name", "mech_gpu", "-C", "opt-level=0", "-C", "codegen-units=32",
             "-Zno-parallel-backend", "hosts/gpu/src/lib.rs", "-o", binary])
        run("checked-entry", [binary, "compact::checked_entry", "--test-threads=1"])
        run("invocation", [binary, "compact_invocation", "--test-threads=1"])
        binaries.append(binary)
    if args.suite in ("packaging", "all"):
        binary = build("packaging-regressions", "packaging-probe.rs",
                       inputs + ("mech_gpu", "mech_build", "mech_runtime", "serde_json", "sha2", "tempfile"),
                       sha2_release="0.10", CARGO_MANIFEST_DIR=str(checkout))
        run("packaging", [binary, "--nocapture"])
        binaries.append(binary)
    with (output / "binaries.sha256").open("w") as dest:
        subprocess.run(["shasum", "-a", "256", link, *binaries], stdout=dest, check=True)


if __name__ == "__main__":
    main()
