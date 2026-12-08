"""Build the isolated GPU compiler crate against the recorded release dependencies."""

from argparse import ArgumentParser
import json
import os
from pathlib import Path
import subprocess


def release_dependency(target, name, fingerprint):
    expected = fingerprint.to_bytes(8, "little").hex()
    candidates = []
    for marker in (target / ".fingerprint").glob(f"*/lib-{name}"):
        if marker.read_text().strip() != expected:
            continue
        extra = marker.parent.name.rsplit("-", 1)[1]
        binary = target / "deps" / f"lib{name}-{extra}.rlib"
        if binary.is_file():
            candidates.append(binary)
    if len(candidates) != 1:
        raise ValueError(f"expected one cached archive for {name}, found {candidates}")
    return candidates[0]


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("target", type=Path, help="existing release build directory")
    cli.add_argument("--source", type=Path, help="optional unchanged GPU crate source for a matched control")
    cli.add_argument("--output", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    target = args.target.resolve()
    source = (args.source or stage / "src").resolve()
    output = (args.output or stage / ("librebase_check.rmeta" if args.check else "libmech_gpu_monotone.rlib")).resolve()
    cached_id = "4dc5beea81bb8650"
    fingerprint = target / ".fingerprint" / f"mech-gpu-{cached_id}" / "lib-mech_gpu.json"
    settings = json.loads(fingerprint.read_text())
    arguments = ["rustc", "--crate-name", "mech_gpu", "--edition", "2024", "--crate-type", "rlib",
                 f"--emit={'metadata' if args.check else 'link'}", "-C", "opt-level=3",
                 "-C", "debuginfo=0", "-L", f"dependency={target / 'deps'}", *settings["rustflags"]]
    for feature in json.loads(settings["features"]):
        arguments.extend(("--cfg", f'feature="{feature}"'))
    for _, name, _, dependency in settings["deps"]:
        archive = release_dependency(target, name, dependency)
        arguments.extend(("--extern", f"{name}={archive}"))
    arguments.extend((str(source / "lib.rs"), "-o", str(output)))
    env = {**os.environ, "CARGO_PKG_VERSION": "0.3.5"}
    dep_info = (target / "deps" / f"mech_gpu-{cached_id}.d").read_text()
    owner_key = "# env-dep:MECH_INLINE_OWNER_RECORDS="
    for line in dep_info.splitlines():
        if line.startswith(owner_key):
            env["MECH_INLINE_OWNER_RECORDS"] = line.removeprefix(owner_key)
            break
    else:
        env.pop("MECH_INLINE_OWNER_RECORDS", None)
    output.with_suffix(".command.json").write_text(json.dumps(arguments, indent=2) + "\n")
    subprocess.run(arguments, cwd=stage, env=env, check=True)
