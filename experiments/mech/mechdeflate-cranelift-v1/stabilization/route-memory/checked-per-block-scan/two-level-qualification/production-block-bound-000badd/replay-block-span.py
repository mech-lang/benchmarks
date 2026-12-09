#!/usr/bin/env python3
"""Replay the collected-block visit bound and two source mutations."""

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
parser.add_argument("frozen_encoder", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--artifact-helper", type=Path,
                    default=here.parent / "header-resource-slice-a9e83d2/regression-harness/run-regressions.py")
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
text = (here.parent / "production-admission-6f83671/scan-source-replay/probe-template.rs").read_text().replace("/* ROW_TYPES */", row_types)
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

frozen = args.frozen_encoder.resolve()
inputs = {"frozen": frozen}
source = frozen.read_text()
mutations = {
    "span": ("block-length := collected.block-end - collected.block-begin",
             "block-length := collected.next-position - collected.block-begin"),
    "advance": ("optimal-literal-counts(input, begin, length, at + 1u64, next)",
                "optimal-literal-counts(input, begin, length, at + 2u64, next)"),
}
for case, (before, after) in mutations.items():
    assert source.count(before) == 1
    mutation = output / f"{case}.mec"
    mutation.write_text(source.replace(before, after, 1))
    inputs[case] = mutation

results = {}
for case, path in inputs.items():
    raw = output / f"{case}.log"
    with raw.open("w") as destination:
        subprocess.run([probe, path], check=True, stdout=destination)
    forms = {}
    with raw.open() as evidence:
        for line in evidence:
            if not line.startswith("proof "):
                continue
            _, form, body = line.split(" ", 2)
            inventory = json.loads(body)["14"]["inventory"]
            scope = next(item for item in inventory["loops"] if item["header"] == 2821)
            if case == "frozen":
                visits = scope["visits"]
                assert visits["domain"] == "whole_call"
                op, left, right = inventory["expressions"][visits["expression"]]
                assert op == 2 and left == right and inventory["expressions"][left] == [1, 0, 5]
                assert next(effect for effect in inventory["effects"]
                            if effect["site"] == 2845)["unresolved"] is None
            else:
                assert scope["visits"] is None
            forms[form] = {
                "scope": scope,
                "source_gap": inventory["source_gap"],
                "unresolved_effects": len(inventory["unresolved_effects"]),
                "invocation_bounds": sum(item["invocation_visits"] is not None
                                         for item in inventory["loops"]),
            }
    assert forms.keys() == {"source", "decoded"} and forms["source"] == forms["decoded"]
    results[case] = forms
(output / "span-check.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
