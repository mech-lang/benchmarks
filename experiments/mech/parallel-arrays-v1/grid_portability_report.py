"""Verify the CPU and Metal observations before comparing the two schedules."""
import argparse
import csv
import json
import math
from pathlib import Path
import sys
import tempfile

from baseline_cpu import checked_time
from draft16_suite import archive, check
from grid_portability import (GPU, PRIOR, SOURCE, STUDY, TARGETS, WORKER, build,
                              check_dispatches, file_digest, order)


def load(directory):
    return {key: json.loads((directory/(key+".json")).read_text())
            for key in ("build", "controls", "cpu", "gpu")}


def verify_build(record, prior):
    for path, name in [(SOURCE,"source"), (GPU/"MultiGrid.metal","control"),
                       (GPU/"MultiGrid.swift","control_host"), (WORKER,"worker_source")]:
        check(record[name+"_sha256"], file_digest(path), name)
    check(record["source_sha256"], prior["runs"][0]["build"]["source_sha256"], "unchanged source")
    check(set(record["builds"]), set(TARGETS), "targets")
    check(len([line for line in SOURCE.read_text().splitlines()
               if line.strip() and not line.lstrip().startswith("--")]), 71, "lines of Mech")
    for target in TARGETS[:-1]:
        item = record["builds"][target]
        for key in ("driver_sha256", "source_sha256"):
            check(item[key], record[key], key)
        check(item["decoded_identical"], True, "decoded artifact")
        for key in ("periodic_sites","selected_sites","expanded_sites"):
            if item[key] <= 0:
                raise ValueError(f"missing {key}")
    check(record["builds"]["one"]["object_sha256"], prior["runs"][0]["build"]["object_sha256"],
          "one-worker code")


def recompile(mech, saved):
    with tempfile.TemporaryDirectory() as tmp:
        now = build(mech, Path(tmp))
    # The worker links the compact runtime separately from the emitted object.
    check(now["mech_revision"], saved["mech_revision"], "compiler and runtime revision")
    # Rust executables and linked dynamic libraries may include the build path.
    for key in ("bridge_sha256","arithmetic_sha256","source_sha256","worker_source_sha256",
                "control_sha256","control_host_sha256"):
        check(now[key], saved[key], key)
    for target in TARGETS:
        keys = ("shader_sha256",) if target == "hand" else (
            "object_sha256", "periodic_sites", "selected_sites", "expanded_sites", "decoded_identical")
        for key in keys:
            check(now["builds"][target][key], saved["builds"][target][key], target+" "+key)


def verify_controls(cases):
    prior = archive(PRIOR+"/grid-controls")["runs"]
    check(len(cases), 48, "controls")
    for row, expected in zip(cases, prior, strict=True):
        for key in ("n","kind","input_sha256"):
            check(row[key], expected[key], "control "+key)
        check(row["steps"], expected["cycles"], "smoothing cycles")
        check(row["results"], {s: expected["checked"]["result"] for s in TARGETS}, "control residuals")


def verify_group(group, report, record, prior, *, supplement=False):
    for key in ("system","cpu","power","cfal","gcc"):
        check(report[key], prior[key], key)
    for key in ("mech_revision","source_sha256"):
        check(report[key], record[key], key)
    check(report["kernel"], group, "group")
    check(report["workers"], 4 if group == "cpu" else 0, "worker count")
    check([r["dataset"] for r in report["runs"]], list(STUDY), "NAS classes")
    for row, ref in zip(report["runs"], prior["runs"], strict=True):
        label = row["dataset"]
        check((row["n"], row["steps"]), STUDY[label], "problem size")
        for key in ("dataset","n","steps","input_sha256","native_sha256"):
            check(row[key], ref[key], label+" "+key)
        check(report["page_bytes"], ref["page_size"], "page size")
        check([s["side"] for s in row["launches"]], order(group, label, supplement=supplement),
              "paired launch order")
        for call in row["launches"]:
            side = call["side"]
            sha = ref["native_sha256"] if side == "nas" else record["builds"][side]["worker_sha256"]
            check(call["executable_sha256"], sha, "timed worker")
            if checked_time(call["seconds"]) > checked_time(call["process_seconds"]):
                raise ValueError("timer exceeds process duration")
            check(set(call["vm_pages"]), {"Compressions","Decompressions","Swapins","Swapouts"}, "VM counters")
            if any(type(v) is not int or v < 0 for v in call["vm_pages"].values()):
                raise ValueError("invalid page count")
            if side == "nas":
                check(call["verified"], True, "NAS self-test")
                if not math.isclose(float.fromhex(call["result"]), ref["reference"], rel_tol=1e-8):
                    raise ValueError("NAS residual differs")
            else:
                check(call["result"], ref["residual"].hex(), "strict Mech RMS")
            if group == "cpu":
                check(call["workers"], 4, "observed workers")
                if side == "team" and call["batches"] < ref["steps"]:
                    raise ValueError("missing parallel grid visits")
            else:
                check(call["device"], prior["cpu"], "GPU")
                if checked_time(call["gpu_seconds"]) > call["seconds"]:
                    raise ValueError("invalid device time")
                if side == "metal":
                    if call["prepared"] < 1:
                        raise ValueError("no pipelines prepared")
                    events = {tuple(map(int,k.split("/"))):v for k,v in call["dispatches"].items()}
                    check_dispatches(events, ref["n"], ref["steps"])
                    if (ref["n"],5) not in events:
                        raise ValueError("no in-place update")
                else:
                    check(call["submissions"], ref["steps"], "control submissions")
            if side in ("team","metal") and call["peak_bytes"] <= 0:
                raise ValueError("missing peak")


def mean(row, name, key="seconds"):
    values = [checked_time(c[key]) for c in row["launches"] if c["side"] == name]
    return math.fsum(values) / len(values)


def summarize(data):
    prior = archive(PRIOR+"/multigrid")
    record = data["build"]
    verify_build(record, prior)
    verify_controls(data["controls"])
    for group in ("cpu","gpu"):
        verify_group(group, data[group], record, prior)
    rows = []
    previous = archive(PRIOR+"/order-repeat")
    for cpu, gpu, one in zip(data["cpu"]["runs"], data["gpu"]["runs"], previous, strict=True):
        check(one["dataset"], cpu["dataset"], "serial class")
        serial = dict(launches=[dict(side=c["worker"], seconds=c["seconds"]) for c in one["samples"]])
        team, metal = mean(cpu,"team"), mean(gpu,"metal")
        rows.append(dict(dataset=cpu["dataset"], n=cpu["n"], steps=cpu["steps"],
                         nas_over_mech_one_archived=mean(serial,"nas")/mean(serial,"current"),
                         nas_over_mech_four=mean(cpu,"nas")/team,
                         hand_over_mech_metal=mean(gpu,"hand")/metal,
                         hand_over_mech_device_only=mean(gpu,"hand","gpu_seconds")/mean(gpu,"metal","gpu_seconds"),
                         mech_metal_over_mech_four=metal/team))
    return rows


def write(data, out):
    rows = summarize(data)
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--recompile", type=lambda s: Path(s).resolve())
    args = parser.parse_args()
    data = load(args.directory)
    if args.recompile:
        recompile(args.recompile, data["build"])
    write(data, sys.stdout)
