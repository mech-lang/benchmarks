"""Validate the FP32 row-product comparisons and print the measured ratios."""

import argparse
import json
import math
import statistics
from pathlib import Path

from attention_order_check import BASELINE, NAMES, rotations
from baseline_report import verify
from run import ROOT

ARCHIVE = ROOT / "results/apple-m1-packed-rows"


def times(values):
    if len(values) != 2 or not all(math.isfinite(x) and x > 0 for x in values):
        raise ValueError("missing or invalid attention time")
    return values


def observations(record, kind, study):
    hashes = record["output_sha256"]
    if (hashes["previous"] != hashes["current"] or len(hashes["current"]) != 64
            or len(hashes["neon"]) != 64 or not 0 <= record["max_abs_error"] <= 2e-6):
        raise ValueError("mismatched output")
    if kind == "uniform":
        if (record["input_sha256"] != study["input_sha256"]
                or hashes["current"] != study["output_sha256"]
                or hashes["neon"] != study["optimized_sha256"]
                or record["max_abs_error"] != study["optimized_max_abs_error"]):
            raise ValueError("study input or result changed")
    elif (record["input_sha256"] == study["input_sha256"] or hashes["current"] == study["output_sha256"]
          or hashes["neon"] == study["optimized_sha256"]):
        raise ValueError("missing nonuniform control")
    result = {name: [] for name in NAMES}
    for order, call in zip(rotations(kind == "mixed"), record["calls"], strict=True):
        if tuple(call["order"]) != order or tuple(call["seconds"]) != order:
            raise ValueError("unbalanced comparison")
        for name in order:
            result[name].extend(times(call["seconds"][name]))
    return result


def compare(current, order, previous):
    for key in ("kernel", "workers", "cpu", "system", "power", "gcc", "cfal", "flags", "block", "mixed_controls",
                "main_sha256", "matmul_sha256", "neon_sha256", "mech_source_sha256", "executable_sha256"):
        if current[key] != previous[key]:
            raise ValueError(f"control changed: {key}")
    if (order["workers"] != current["workers"] or current["workers"] != 1
            or order["executable_sha256"] != current["executable_sha256"]
            or order["previous_driver_sha256"] == order["current_driver_sha256"]
            or order["current_driver_sha256"] != current["driver_sha256"]):
        raise ValueError("unmatched builds")
    tables = {}
    for kind in ("uniform", "mixed"):
        tables[kind] = [
            "| Shape | Old Mech (s) | New Mech (s) | C (s) | New / C | Median ratio | Mech speedup | Max error vs C |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    standard = [
        "| Shape | New Mech (s) | Fresh C (s) | New / fresh C | Earlier C (s) | New / earlier C | Rotated Mech / earlier C |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for old, now, trial in zip(previous["runs"], current["runs"], order["runs"], strict=True):
        n, d = old["n"], old["d"]
        shape = f"{n:,} × {d}"
        for row in (now, trial):
            if (row["n"], row["d"]) != (n, d):
                raise ValueError("different study geometry")
        verify("attention", current, now, "optimized")
        if any(now[k] != old[k] for k in ("input_sha256", "output_sha256", "optimized_sha256")):
            raise ValueError("different study inputs or results from the earlier comparison")
        before, after = (trial["builds"][name] for name in ("previous", "current"))
        layout = after["layout"]
        if (before["host_sha256"] != after["host_sha256"] or layout["workers"] != 1
                or layout["schedule"] != "row-products" or layout["element"] != "f32"
                or layout["output_shape"] != [n, d]
                or before["layout"] != dict(layout, scratch_bytes=layout["scratch_bytes"] + 8 * n * 4)):
            raise ValueError("unexpected runner, layout or scratch size")
        m, c, prior = (statistics.mean(times(t)) for t in (now["mech"], now["optimized"], old["optimized"]))
        for kind, lines in tables.items():
            record = trial[kind]
            t = observations(record, kind, now)
            earlier, mech, neon = (statistics.mean(t[name]) for name in NAMES)
            if kind == "uniform":
                standard.append(f"| {shape} | {m:.4f} | {c:.4f} | {m/c:.3f}× | "
                                f"{prior:.4f} | {m/prior:.3f}× | {mech/prior:.3f}× |")
            median = statistics.median(t["current"]) / statistics.median(t["neon"])
            lines.append(f"| {shape} | {earlier:.4f} | {mech:.4f} | {neon:.4f} | {mech/neon:.3f}× | "
                         f"{median:.3f}× | {earlier/mech:.3f}× | {record['max_abs_error']:.3g} |")
    return {name: "\n".join(rows) for name, rows in dict(tables, standard=standard).items()}


def report(folder):
    return compare(*(json.loads(path.read_text()) for path in
                     (folder / "attention.json", folder / "order.json", BASELINE)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?", default=ARCHIVE)
    for key, table in report(parser.parse_args().directory).items():
        print(f"## {key.title()}\n\n{table}\n")
