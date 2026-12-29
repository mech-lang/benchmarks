"""Rebuild the M1 speed ratios from like-for-like CFAL baseline calls."""

import argparse
import csv
import json
import math
import statistics
from pathlib import Path

from baseline_cpu import FLAGS, PARLAY, REVISION, STRICT, frame_template, framed_source
from nbody_report import relative_speed
from portability import datasets
from qualify import POINTS
from run import ROOT, digest, file_digest

FILES = {
    "nbody": "nbody.json",
    "attention": "attention.json",
    "mg": "grid-mech.json",
    "quickhull": "hull-mech.json",
}
NAMES = {"nbody": "N-body", "attention": "Attention", "mg": "MultiGrid", "quickhull": "Quickhull"}
NATIVE = {
    "nbody": "OpenMP C",
    "attention": "Tiled C (NEON)",
    "mg": "NAS Fortran",
    "quickhull": "PBBS C++",
}


def key(kernel, record):
    n = record["n"]
    if kernel == "nbody":
        return f"{n // 1000}k"
    if kernel == "attention":
        return f"{n}-{record['d']}"
    return record["dataset"]


def verify(kernel, report, row, variant):
    """Keep mismatched trajectories as timings only. Never silently substitute a build."""
    passed = row[variant + "_matched"]
    if kernel == "nbody":
        if report["builds"][variant]["flags"] != (
            STRICT if variant == "strict" else FLAGS
        ) or report["mech_source_sha256"] != file_digest(ROOT / "nbody-openmp.mec"):
            raise ValueError("different N-body build")
        diff = row[variant + "_max_abs_error"]
        if not math.isfinite(diff) or (diff == 0) != (
            row[variant + "_sha256"] == row["mech_sha256"]
        ):
            raise ValueError("inconsistent final coordinates")
        if variant == "strict" and not passed:
            raise ValueError("strict build failed validation")
        return "timing only" if not passed else ("exact" if diff == 0 else "within tolerance")
    if kernel == "attention":
        previous = json.loads(
            (ROOT / "results/apple-m1-qualification/array-attention-full.json").read_text()
        )
        (ref,) = [r for r in previous["runs"] if r["case"] == key(kernel, row)]
        if (
            not passed
            or report["block"] != 128
            or report["flags"] != FLAGS
            or report["neon_sha256"] != file_digest(ROOT / "m1/baselines/neon.h")
            or report["mech_source_sha256"] != file_digest(ROOT / "attention-f32.mec")
            or any(ref[k] != row[k] for k in ("input_sha256", "output_sha256"))
            or not row["optimized_max_abs_error"] <= 2e-6
            or [(control["n"], control["d"]) for control in report["mixed_controls"]]
            != [(256, 64), (256, 128)]
            or not all(control["max_abs_error"] <= 2e-6 for control in report["mixed_controls"])
        ):
            raise ValueError("unmatched attention")
        return "within tolerance"
    if kernel == "mg":
        if (
            not passed
            or not row["nas_verified"]
            or row["build"]["host_sha256"] != file_digest(ROOT / "m1/baselines/grid_worker.rs")
            or row["build"]["source_sha256"] != file_digest(ROOT / "multigrid-stencil.mec")
            or not math.isclose(row["optimized_residual"], row["mech_residual"], rel_tol=1e-8)
        ):
            raise ValueError("unverified residual")
        return "residual"
    if (
        report["parlay"] != PARLAY
        or report["template_sha256"] != digest(frame_template().encode())
        or row["input_md5"] != POINTS[row["dataset"]]
        or report["build"]["host_sha256"] != file_digest(ROOT / "m1/baselines/hull_worker.rs")
        or report["build"]["source_sha256"] != digest(framed_source(report["levels"]).encode())
    ):
        raise ValueError("unmatched hull contract")
    if row["mech_sha256"] == row["optimized_sha256"]:
        if not passed or row["mech_count"] != row["optimized_count"]:
            raise ValueError("inconsistent hull counts")
        return "exact indices"
    raise ValueError("different hulls")


def collect(directory):
    runs = {}
    hosts = set()
    for kernel, filename in FILES.items():
        report = json.loads((directory / filename).read_text())
        workers = 4 if kernel == "nbody" else 1
        if (
            report["kernel"] != ("multigrid" if kernel == "mg" else kernel)
            or report["cfal"] != REVISION
            or report["workers"] != workers
            or report["cpu"] != "Apple M1"
            or "AC Power" not in report["power"]
        ):
            raise ValueError(f"unmatched host or version in {filename}")
        hosts.add((report["system"], report["mech_revision"]))
        for row in report["runs"]:
            case = (kernel, key(kernel, row))
            if case in runs:
                raise ValueError("duplicate dataset")
            runs[case] = (report, row)

    out = []
    for ds in datasets(True):
        kernel, name = ds["workload"], ds["dataset"]
        report, row = runs.pop((kernel, name))
        if (
            row["n"] != int(ds["n"])
            or str(row.get("steps", "")) != ds["steps"]
            or str(row.get("d", "")) != ds["d"]
            or len(row["input_sha256"]) != 64
        ):
            raise ValueError("wrong study dimensions")
        for variant in ["optimized", "strict"] if kernel == "nbody" else ["optimized"]:
            check = verify(kernel, report, row, variant)
            m, b = row["mech"], row[variant]
            if len(m) < 2 or len(m) != len(b) or not all(t > 0 and math.isfinite(t) for t in m + b):
                raise ValueError("missing or invalid samples")
            mt, bt = statistics.mean(m), statistics.mean(b)
            out.append(
                dict(
                    workload=kernel,
                    dataset=name,
                    workers=report["workers"],
                    variant=variant,
                    calls=len(m),
                    mech_seconds=mt,
                    baseline_seconds=bt,
                    mech_relative_to_mech=1.0,
                    baseline_relative_to_mech=relative_speed(mt, bt),
                    validation=check,
                    evidence=FILES[kernel],
                )
            )
    if runs or len(hosts) != 1:
        raise ValueError("different hosts, compiler versions or extra cases")
    return out


def generate(directory):
    rows = collect(directory)
    with (directory / "comparison.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    counts = {r["calls"] for r in rows}
    calls = str(next(iter(counts))) if len(counts) == 1 else "two or more"
    validated = [
        r for r in rows if r["variant"] == "optimized" and r["validation"] != "timing only"
    ]
    ordered = [r for r in rows if r["variant"] == "strict"]
    wins = sum(r["baseline_relative_to_mech"] > 1 for r in validated)
    ordered_wins = sum(r["baseline_relative_to_mech"] < 1 for r in ordered)
    wins_text = f"all {wins}" if wins == len(validated) else f"{wins} of {len(validated)}"
    ordered_text = (
        "all three" if ordered_wins == len(ordered) == 3 else f"{ordered_wins} of {len(ordered)}"
    )
    lines = [
        "# Optimized CPU baselines on Apple M1",
        "",
        f"Of the 13 main comparisons, {len(validated)} passed output validation. The baseline was",
        f"faster in {wins_text}. With ordered floating-point arithmetic in C,",
        f"Mech was faster on {ordered_text} N-body sizes.",
        "",
        "Each speed is mean Mech seconds divided by mean baseline seconds.",
        "**Mech = 1.000×** in every row. Higher is faster. Each time is the",
        f"mean of {calls} full calls per implementation. These are exploratory measurements.",
        "The [method](README.md) covers input matching and the M1 port.",
        "The [CSV](comparison.csv) retains unrounded times and speeds.",
        "",
    ]
    for variant in ("optimized", "strict"):
        if variant == "strict":
            lines += [
                "## N-body with ordered floating-point arithmetic",
                "",
                "The same C source was also built with `-O3 -fno-math-errno -ffp-contract=off`.",
                "These rows use the same Mech calls as above.",
                "",
            ]
        elif any(r["validation"] == "timing only" for r in rows):
            lines += [
                "Rows marked **timing only** ended at different positions with fast math.",
                "See the ordered C results below for matching N-body trajectories.",
                "",
            ]
        lines += [
            "| Dataset | Workers | Baseline | Mech (s) | Baseline (s) | Mech | Baseline speed | Check |",
            "|---|---:|---|---:|---:|---:|---:|---|",
        ]
        for r in rows:
            if r["variant"] != variant:
                continue
            kernel = r["workload"]
            dataset = r["dataset"].replace("-", " × ")
            label = NAMES[kernel] + " " + dataset
            lines.append(
                f"| [{label}]({r['evidence']}) | {r['workers']} | {NATIVE[kernel]} "
                f"| {r['mech_seconds']:.4f} | {r['baseline_seconds']:.4f} | 1.000× "
                f"| **{r['baseline_relative_to_mech']:.3f}×** | {r['validation']} |"
            )
        lines.append("")
    (directory / "comparison.md").write_text("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    generate(parser.parse_args().directory)
