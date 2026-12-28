"""Check paired CPU results against the full runs and print ratios relative to Mech."""
import argparse
import json
import math
from pathlib import Path

from draft16_report import validate
from draft16_suite import archive, check


def verify(report, controls):
    old = archive("apple-m1-full-draft16/multigrid")
    for run in (old, report):
        validate("multigrid", run)
    for field in ("system", "power", "cfal", "gcc"):
        check(report[field], old[field], field)
    check(controls["mech_revision"], report["mech_revision"], "timed revision")
    check(controls["previous_revision"], old["mech_revision"], "previous revision")
    for key in ("checked", "current", "hybrid"):
        build = controls["builds"][key]
        check(build["decoded_identical"], True, "decoded program")
        check(build["source_sha256"], old["runs"][0]["build"]["source_sha256"], "one Mech source")
        if key != "checked":
            check(build["scans"], {"compress-positions": 2, "expand-positions": 2}, "transfers")
            check(any(g.get("compression_bound") is not None for g in build["grids"]),
                  key == "current", "filtered traversal")
        if not build["grids"] or any(g["metal"] != (key == "hybrid") for g in build["grids"]):
            raise ValueError("wrong device schedule")
    cases = {(n, steps, kind) for n in (4, 8, 16, 32, 64, 128) for steps in (1, 2, 4, 7)
             for kind in ("asymmetric", "mixed")}
    check(len(controls["runs"]), len(cases), "control count")
    check({(r["n"], r["cycles"], r["kind"]) for r in controls["runs"]}, cases, "coverage")
    archived = archive("apple-m1-full-draft16/grid-controls")
    reference = {(r["n"], r["cycles"], r.get("kind")): r
                 for r in archived["runs"] + [archived["nas"]]}
    for row in controls["runs"] + [controls["nas"]]:
        previous = reference.get((row["n"], row["cycles"], row.get("kind")))
        if previous is None:
            raise ValueError("control case missing from the reference")
        check(row["input_sha256"], previous["input_sha256"], "control input")
        expected = previous["checked"]["result"]
        for key in ("checked", "current", "hybrid"):
            check(row[key]["result"], expected, "complete residual bits")
            dispatches = row[key]["metal_dispatches"]
            check(bool(dispatches), key == "hybrid", "Metal dispatch")
            if key == "hybrid" and dispatches.get(str(row["n"]), 0) < 1:
                raise ValueError("missing full-size dispatch")
    check(controls["nas"]["reference"], report["runs"][0]["reference"], "reference residual")
    check(controls["nas"]["native_sha256"], report["runs"][0]["native_sha256"], "NAS A")
    check(controls["nas"]["input_sha256"], report["runs"][0]["input_sha256"], "NAS A grid")
    check(len(controls["paired"]), 4, "order pairs")
    results = []
    for prior, current in zip(old["runs"], report["runs"], strict=True):
        name = current["dataset"]
        for key, run in (("checked", prior), ("current", current)):
            check(run["build"]["object_sha256"], controls["builds"][key]["object_sha256"], "code")
        check(current["build"]["host_sha256"], prior["build"]["host_sha256"], "host")
        check(current["residual"].hex(), prior["residual"].hex(), "FP64 residual")
        paired = [row for row in controls["paired"] if row["dataset"] == name]
        speedup = None
        if name != "C":
            check([p["order"] for p in paired], [["checked", "current"], ["current", "checked"]],
                  "launch order")
            for sample in paired:
                check(sample["input_sha256"], current["input_sha256"], "paired input")
                for key in ("current", "checked"):
                    check(sample[key]["result"], current["residual"].hex(), "paired result")
                    seconds = sample[key]["seconds"]
                    if not math.isfinite(seconds) or seconds <= 0:
                        raise ValueError("invalid paired measurement")
            speedup = sum(p["checked"]["seconds"] for p in paired)/sum(p["current"]["seconds"] for p in paired)
        results.append((name, prior["mech"][0]/current["mech"][0], speedup,
                        prior["native"][0]/current["mech"][0], current["ratio"]))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    report, controls = (json.loads((args.folder / f"{name}.json").read_text())
                        for name in ("multigrid", "grid-controls"))
    print("| Class | Previous Mech | Previous Mech in both orders | Prior NAS | Fresh NAS |")
    print("|---|---:|---:|---:|---:|")
    for name, previous, paired, fixed, fresh in verify(report, controls):
        pair = "—" if paired is None else f"{paired:.3f}×"
        print(f"| {name} | {previous:.3f}× | {pair} | {fixed:.3f}× | {fresh:.3f}× |")


if __name__ == "__main__":
    main()
