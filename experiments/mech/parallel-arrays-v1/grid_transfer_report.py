"""Check paired CPU results against the full runs and print ratios relative to Mech."""
import argparse
import json
import math
from pathlib import Path

from draft16_report import TYPED_GRID, record_control, typed_grid, validate
from draft16_suite import archive, check
from run import digest


TYPED_ARCHIVES = ("apple-m1-grid-record", "apple-m1-grid-bounds", "apple-m1-grid-states", "apple-m1-grid-stream")


def verify_bands(builds, *, same_source=False):
    """Check the repeated-input and plane schedules on both CPU sources."""
    keys = ("checked", "current") if same_source else ("current", "unchanged", "record")
    for key in keys:
        grids = builds[key]["grids"]
        strips = [g for g in grids if g.get("strips")]
        if not any(g.get("repeated_input") is not None for g in strips):
            raise ValueError("missing immutable grid peer")
        if not any(g.get("reuse_strips") for g in strips):
            raise ValueError("missing in-place band")
        for grid in strips:
            if grid["saved_vector_ops"] < 6:
                raise ValueError("insufficient work saved")
            for field in ("strips", "reuse_strips"):
                leaf = grid.get(field)
                if leaf and (leaf["stack_bytes"] < 64*1024 or leaf["code_bytes"] <= 0):
                    raise ValueError("incomplete band resource accounting")
    for g in builds["hybrid"]["grids"]:
        if g.get("strips") or g.get("reuse_strips") or g.get("repeated_input") is not None:
            raise ValueError("unexpected CPU grid schedule on Metal")


def verify_streams(builds, old, report, *, padded):
    current = builds["current"]
    scans = current.get("expansions", [])
    check(len(scans), 2, "expanded maps")
    if not all(s.get("unobserved_fill_sign") is True for s in scans):
        raise ValueError("missing zero-sign proof")
    streams = [s["stream"] for s in scans if s.get("stream")]
    check(len(streams), 1, "streamed chains")
    plan = streams[0]
    check([plan[k] for k in ("band_rows", "halo_rows", "scratch_planes")], [64, 4, 16], "row storage")
    check([leaf["zero_terms"] for leaf in plan["stages"]], [False, True, True], "zero products")
    for leaf in plan["stages"]:
        if leaf["code_bytes"] <= 0 or leaf["stack_bytes"] < 0:
            raise ValueError("missing stage accounting")
    if not any(g.get("zero_terms") and g.get("measured_bound_output") for g in current["grids"]):
        raise ValueError("missing checked zero-term elimination")
    hybrid = builds["hybrid"]
    if hybrid.get("expansions") or any(g.get("zero_terms") for g in hybrid["grids"]):
        raise ValueError("unexpected CPU schedules on Metal")
    check(plan.get("padding_words", 0), 8 if padded else 0, "scratch padding")
    if padded:
        filters = [g for g in current["grids"] if g.get("compression_phase") is not None]
        # Count the emitted grid loops, including both versions of each filter.
        earlier = [g for g in builds["checked"]["grids"] if g.get("compression_phase") is not None]
        check(len(filters), len(earlier), "filtered grids")
        for grid in filters:
            leaf = grid.get("selected") or {}
            if leaf.get("code_bytes", 0) <= 0 or leaf.get("stack_bytes", -1) < 0:
                raise ValueError("missing selected row accounting")
    for prior, now in zip(old["runs"], report["runs"], strict=True):
        if padded:
            check(now["peak_payload_bytes"], prior["peak_payload_bytes"], "peak with padding")
        elif now["peak_payload_bytes"] >= prior["peak_payload_bytes"]:
            raise ValueError("no reduction in live array bytes")


def verify(report, controls):
    typed = any(row.get("source") == TYPED_GRID for row in report["runs"])
    same_source = controls.get("same_source", False)
    if same_source:
        check(typed, True, "structural record source")
        previous = controls.get("previous_archive", TYPED_ARCHIVES[0])
        if previous not in TYPED_ARCHIVES:
            raise ValueError("unknown typed comparison")
        old = archive(f"{previous}/multigrid")
        check(report["runs"][0]["build"]["source_sha256"],
              old["runs"][0]["build"]["source_sha256"], "identical source")
    else:
        old = archive("apple-m1-grid-transfers/multigrid" if typed else "apple-m1-full-draft16/multigrid")
    validate("multigrid", old, typed=same_source)
    validate("multigrid", report, typed=typed)
    banded = typed and any("strips" in g for g in controls["builds"].get("current", {}).get("grids", []))
    variants = ["checked"]
    if typed and not same_source:
        variants.append("unchanged")
    if not same_source and (banded or "record" in controls["builds"]):
        variants.append("record")
    variants.extend(["current", "hybrid"])
    check(set(controls["builds"]), set(variants), "required builds")
    for field in ("system", "power", "cfal", "gcc"):
        check(report[field], old[field], field)
    check(controls["mech_revision"], report["mech_revision"], "timed revision")
    check(controls["previous_revision"], old["mech_revision"], "previous revision")
    for key in variants:
        build = controls["builds"][key]
        check(build["decoded_identical"], True, "decoded program")
        source = old if key in ("checked", "unchanged") else report
        first = source["runs"][0]
        sha = digest(record_control(typed_grid(first))) if key == "record" else first["build"]["source_sha256"]
        check(build["source_sha256"], sha, "Mech source")
        if key != "checked":
            check(build["driver_sha256"], report["driver_sha256"], "current compiler")
            expected = {"compress-positions": 2, "expand-positions": 2}
            if typed and key != "hybrid":
                expected["expanded-grid"] = 2
            check(build["scans"], expected, "transfers")
            filters = [g for g in build["grids"] if g.get("compression_bound") is not None]
            check(bool(filters), key != "hybrid", "filtered traversal")
            if typed:
                for grid in build["grids"]:
                    expected_phase = [1, 1, 1] if grid.get("compression_bound") is not None else None
                    check(grid.get("compression_phase"), expected_phase, "selected coordinates")
        if not build["grids"] or any(g["metal"] != (key == "hybrid") for g in build["grids"]):
            raise ValueError("wrong device schedule")
    if same_source:
        grids = controls["builds"]["current"]["grids"]
        if not any(g.get("tracked_bound_output") for g in grids):
            raise ValueError("missing producer bound")
        if not any(g.get("tracked_bound_inputs", 0) and g.get("reuse") for g in grids):
            raise ValueError("missing consumer bound")
        if previous in ("apple-m1-grid-bounds", "apple-m1-grid-states", "apple-m1-grid-stream"):
            if not any(g.get("measured_bound_output") and not g.get("reuse") for g in grids):
                raise ValueError("missing measured bound on a fresh output")
        if previous in ("apple-m1-grid-states", "apple-m1-grid-stream"):
            verify_streams(controls["builds"], old, report, padded=previous == "apple-m1-grid-stream")
        if controls.get("previous_worker_reused"):
            recorded = archive(f"{previous}/grid-controls")["builds"]["current"]
            for field in ("worker_sha256", "driver_sha256", "object_sha256", "source_sha256"):
                check(controls["builds"]["checked"][field], recorded[field], f"prior {field}")
        if any(g.get("tracked_bound_inputs") or g.get("tracked_bound_output") or g.get("measured_bound_output")
               for g in controls["builds"]["hybrid"]["grids"]):
            raise ValueError("unexpected CPU bounds on Metal")
    if banded or same_source:
        verify_bands(controls["builds"], same_source=same_source)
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
        for key in variants:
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
        check(current["build"]["driver_sha256"], report["driver_sha256"], "timed compiler")
        check(current["build"]["host_sha256"], prior["build"]["host_sha256"], "host")
        check(current["residual"].hex(), prior["residual"].hex(), "FP64 residual")
        paired = [row for row in controls["paired"] if row["dataset"] == name]
        speedup = None
        if name != "C":
            order = variants[:-1]
            check([p["order"] for p in paired], [order, order[::-1]], "launch order")
            for sample in paired:
                check(sample["input_sha256"], current["input_sha256"], "paired input")
                for key in order:
                    check(sample[key]["result"], current["residual"].hex(), "paired result")
                    if same_source:
                        expected = prior if key == "checked" else current
                        check(sample[key]["peak_bytes"], expected["peak_payload_bytes"], "paired storage")
                    seconds = sample[key]["seconds"]
                    if not math.isfinite(seconds) or seconds <= 0:
                        raise ValueError("invalid paired measurement")
            speedup = sum(p["checked"]["seconds"] for p in paired)/sum(p["current"]["seconds"] for p in paired)
        results.append((name, prior["mech"][0]/current["mech"][0], speedup,
                        prior["native"][0]/current["mech"][0], current["ratio"]))
    return results


def contributions(controls):
    """Compare both compilers on the same source, then both sources on the same compiler."""
    for name in ("A", "B"):
        paired = [p for p in controls["paired"] if p["dataset"] == name]
        earlier, unchanged, current = (sum(p[key]["seconds"] for p in paired)
                                       for key in ("checked", "unchanged", "current"))
        yield name, earlier / unchanged, unchanged / current, earlier / current


def source_effects(controls):
    """Keep the compiler fixed while changing one part of the source at a time."""
    for name in ("A", "B"):
        paired = [p for p in controls["paired"] if p["dataset"] == name]
        before, record, current = (sum(p[key]["seconds"] for p in paired)
                                   for key in ("unchanged", "record", "current"))
        yield name, before / record, record / current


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

    if "unchanged" in controls["builds"]:
        print()
        print("| Class | Compiler alone | Source on new compiler | Combined |")
        print("|---|---:|---:|---:|")
        for name, compiler, source, total in contributions(controls):
            print(f"| {name} | {compiler:.3f}× | {source:.3f}× | {total:.3f}× |")

    if "record" in controls["builds"]:
        print()
        print("| Class | Record with original states | Earlier addition with record |")
        print("|---|---:|---:|")
        for name, record, addition in source_effects(controls):
            print(f"| {name} | {record:.3f}× | {addition:.3f}× |")


if __name__ == "__main__":
    main()
