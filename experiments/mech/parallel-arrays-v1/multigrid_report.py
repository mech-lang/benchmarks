"""Compare matched NAS runs with the archived MultiGrid compiler baseline."""

import argparse
import json
import math
import statistics
from pathlib import Path

from baseline_report import FILES, verify
from run import ROOT, file_digest

ORIGINAL = ROOT / "results/apple-m1-baselines"
FOLLOWUP = ROOT / "results/apple-m1-multigrid"


def read(path):
    return json.loads(path.read_text())


def schedule(work):
    """Keep one copy of the metadata shared by all six generated objects."""
    shared = None
    for case in "ABC":
        folder = work / "multigrid" / case
        for stem in ("entry", "decoded"):
            meta = read(folder / f"{stem}.metadata.json")
            record = {k: meta[k] for k in ("object_sha256", "code_bytes", "range_run_maps")}
            if file_digest(folder / f"{stem}.o") != record["object_sha256"]:
                raise ValueError("object does not match the compiler report")
            if shared is not None and record != shared:
                raise ValueError("different compact objects or schedules")
            shared = record
    return shared


def compare(current, codegen, baseline=ORIGINAL):
    previous = read(baseline / FILES["mg"])
    conditions = (
        "kernel", "cpu", "system", "power", "workers", "cfal",
        "source_sha256", "flags", "fortran", "gcc",
    )
    for k in conditions:
        if current[k] != previous[k]:
            raise ValueError(f"changed baseline condition {k}")
    maps = codegen["range_run_maps"]
    if not maps or any(r["lanes"] != 2 for r in maps):
        raise ValueError("missing two-lane map schedule")
    lines = [
        "| Class | Grid | Cycles | Previous Mech (s) | Current Mech (s) | Mech speedup | NAS (s) | NAS speed vs. Mech |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for old, new in zip(previous["runs"], current["runs"], strict=True):
        for k in ("dataset", "n", "steps", "input_sha256", "mech_residual"):
            if old[k] != new[k]:
                raise ValueError(f"changed {k} in class {old['dataset']}")
        if new["build"]["object_sha256"] != codegen["object_sha256"]:
            raise ValueError("schedule for a different object")
        for report, row in ((previous, old), (current, new)):
            verify("mg", report, row, "optimized")
            if len(row["mech"]) != len(row["optimized"]) or len(row["mech"]) < 2:
                raise ValueError("missing samples")
            if not all(t > 0 and math.isfinite(t) for t in row["mech"] + row["optimized"]):
                raise ValueError("invalid time")
        prior = statistics.mean(old["mech"])
        now = statistics.mean(new["mech"])
        nas = statistics.mean(new["optimized"])
        lines.append(
            f"| {new['dataset']} | {new['n']}³ | {new['steps']} | {prior:.3f} | {now:.3f} "
            f"| {prior / now:.2f}× | {nas:.3f} | {now / nas:.2f}× |"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=FOLLOWUP)
    parser.add_argument(
        "--baseline", type=Path, default=ORIGINAL, help="directory with the previous grid-mech.json"
    )
    args = parser.parse_args()
    directory = args.directory
    archive = directory / "codegen.json"
    fresh = (directory / "multigrid").is_dir()
    codegen = schedule(directory) if fresh else read(archive)
    table = compare(read(directory / FILES["mg"]), codegen, args.baseline)
    if fresh:
        archive.write_text(json.dumps(codegen, indent=2) + "\n")
    print(table, end="")
