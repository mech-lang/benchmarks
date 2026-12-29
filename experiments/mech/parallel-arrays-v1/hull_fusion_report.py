"""Validate every launch before reporting SaC / Mech kernel-time ratios."""
import csv
import json
from collections import Counter
from pathlib import Path
import sys

from hull_fusion import ORDERS, PBBS, ROOT, SAC, SOURCE, archive, check, file_digest, ratios


def validate(data):
    ref, sac = archive(PBBS), archive(SAC)
    for k in ("cpu", "power", "system", "workers", "cfal"):
        check(data[k], ref[k], k)
    for k in ("source_sha256", "executable_sha256", "converter_sha256"):
        check(data["sac"][k], sac[k], k)
    check(data["source"], SOURCE.name, "source name")
    check(data["build"]["source_sha256"], file_digest(SOURCE), "compiled source")
    check(data["build"]["host_sha256"], file_digest(ROOT / "m1/baselines/packed_hull_worker.rs"),
          "worker transport")
    check(data["controls"], archive("apple-m1-ordered-scans/controls")["quickhull"], "controls")
    check(len(data["recursive_frames"]), 2, "recursive call sites")
    if not 0 < data["stack_bytes"] <= 65536:
        raise ValueError("invalid stack size")
    counts = Counter({"filter-fold": 2, "filtered-extremum": 2})
    for frame in data["recursive_frames"]:
        check(frame["depth"], 24, "recursion depth")
        if not 0 < frame["depth"] * frame["stack_bytes"] <= data["stack_bytes"]:
            raise ValueError("invalid frame size")
        check(Counter(s["kind"] for s in frame["indexed_scans"]), counts, "recursive scans")
    scans = data["indexed_scans"]
    check(Counter(s["kind"] for s in scans), counts + counts + counts
          + Counter({"lexicographic-extrema": 1}), "whole program scans")
    for s in scans:
        if s["kind"] == "filter-fold":
            check(s["streams"], 2, "paired filters")

    clouds = {r["dataset"]: r for r in ref["runs"]}
    expected = {r["dataset"]: r["calls"][0] for r in sac["runs"]}
    geom = archive("apple-m1-full/sac-quickhull-geometry")["checks"][0]
    check([r["dataset"] for r in data["runs"]], list(ORDERS), "clouds")
    output = {}
    for row in data["runs"]:
        name = row["dataset"]
        ref = clouds[name]
        check(row["n"], ref["n"], "input size")
        check(row["input_sha256"], ref["input_sha256"], "points")
        check(row["count"], ref["optimized_count"], "vertex count")
        calls = row["launches"]
        check([c["program"] for c in calls], ORDERS[name], "order")
        peaks = []
        for call in calls:
            if call["program"] == "mech":
                check(call["ordered_sha256"], ref["optimized_sha256"], "ordered vertices")
                peaks.append(call["peak_bytes"])
            else:
                for k in ("output_sha256", "count", "matched", "expected_sha256",
                          "pbbs_sha256", "pbbs_count"):
                    check(call[k], expected[name][k], k)
                if name == "quadratic":
                    for k in ("corners_sha256", "pbbs_corners_sha256", "same_corners",
                              "corners", "pbbs_corners"):
                        check(call[k], geom[k], k)
        result = ratios(calls)
        check(row["sac_over_mech"], result, "ratios")
        output[name] = [name, result["first"], result["repeat"], *result["pairs"], max(peaks)]
    return [output[k] for k in clouds]


def write(data, stream):
    rows = validate(data)
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["input", "sac_over_mech_first", "sac_over_mech_repeat",
                     "first_pair_1", "first_pair_2", "peak_live_payload_bytes"])
    writer.writerows(rows)


if __name__ == "__main__":
    write(json.loads(Path(sys.argv[1]).read_text()), sys.stdout)
