#!/usr/bin/env python3
"""Replay source/decoded row obligations against a standard artifact catalog."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("checkout", type=Path)
parser.add_argument("artifacts", type=Path)
parser.add_argument("reduced_scan", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--artifact-helper", type=Path,
                    default=here.parent / "regression-harness/run-regressions.py")
args = parser.parse_args()
checkout = args.checkout.resolve()
output = args.output.resolve()
output.mkdir()

spec = spec_from_file_location("standard_catalog", args.artifact_helper.resolve())
loader = module_from_spec(spec)
spec.loader.exec_module(loader)
catalog, native = loader.load_artifacts(args.artifacts.resolve())
names = ("mech_core", "mech_engine", "mech_syntax", "serde", "serde_json")
rlibs = {
    name: loader.select(catalog, name, required=("derive",) if name == "serde" else ())
    for name in names
}
native_artifact = checkout / "hosts/gpu/src/native_artifact"
certificate = (native_artifact / "program/compact/checked_entry/production_entry.rs").read_text()
first = certificate.index("#[derive(Clone, Copy, Debug")
last = certificate.index("#[derive(Clone, Copy, Serialize)]")
row_types = certificate[first:last]
text = (here / "probe-template.rs").read_text().replace("/* ROW_TYPES */", row_types)
text = re.sub(r'"\$MECH/([^"]+)"', lambda m: json.dumps(str(checkout / m[1])), text)
probe_source = output / "probe.rs"
probe_source.write_text(text)
probe = output / "probe"
cmd = ["rustc", "+nightly-2026-03-03", "--edition=2024", "--cfg",
       'feature="canonical-native-program"', "-C", "strip=debuginfo"]
for deps in sorted({lib.parent for lib in rlibs.values()}):
    cmd += ["-L", f"dependency={deps}"]
for lib in sorted(native):
    cmd += ["-L", lib]
for name, lib in rlibs.items():
    cmd += ["--extern", f"{name}={lib}"]
cmd += [str(probe_source), "-o", str(probe)]
(output / "build.command").write_text(shlex.join(cmd) + "\n")
subprocess.run(cmd, check=True)
subprocess.run([sys.executable, "-B", here / "check-local-scan.py", probe, args.reduced_scan.resolve(),
                output / "mutations"], check=True)
