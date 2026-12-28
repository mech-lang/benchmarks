"""Check numerical contracts and launch records before computing time ratios."""
import argparse
import csv
import json
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import array_cpu
from baseline_cpu import checked_time
from nbody_portability import (CONTROL, GPU, SOURCE, STUDY, archive, check, dense_control,
                               digest, file_digest, make_item, make_plans)


def ratio(calls, field="seconds"):
    def elapsed(side):
        return statistics.mean(checked_time(c[field]) for c in calls if c["side"] == side)
    return elapsed("native") / elapsed("mech")


def recompile(mech, directory):
    """Recreate both CPU schedules and the two Metal shaders at each size."""
    driver = mech/"target/release/examples/fused_qualification"
    metal = mech/"hosts/gpu/src/array_aot/metal"
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=mech, text=True).strip()
    receipt = dict(mech_revision=revision, driver_sha256=file_digest(driver),
                   arithmetic_sha256=file_digest(metal/"binary64.metal"),
                   host_sha256=file_digest(metal/"MetalStream.swift"), runs=[])
    for n in STUDY:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            plans = make_plans(argparse.Namespace(driver=driver), metal, folder, n)
            item = dict(n=n, shaders={k: digest(v["source"].encode()) for k,v in plans.items()},
                        pair_block=plans["mech"]["pair_block"],
                        scratch={k:v["layout"]["scratch_bytes"] for k,v in plans.items()},
                        cpu={})
            for workers in (1,4):
                _, build = array_cpu.build(driver, folder, SOURCE, dict(P=[n,3], M=[n,1]), workers)
                item["cpu"][str(workers)] = {k:build[k] for k in
                                             ("objects","layout","host_sha256","source_sha256")}
                check(build["layout"]["inputs"], plans["mech"]["layout"]["inputs"], "shared frame")
            receipt["runs"].append(item)
    path = directory/"recompiled.json"
    if path.exists():
        # A later build can reproduce the artifacts, even if the compiler
        # revision or the executable that emitted them has changed.
        saved = json.loads(path.read_text())
        for field in ("runs", "arithmetic_sha256", "host_sha256"):
            check(receipt[field], saved[field], field)
    else:
        path.write_text(json.dumps(receipt, indent=2)+"\n")


def load(directory):
    def read(rel):
        return json.loads((directory/rel).read_text())
    return read("cpu.json"), [read(f"{n}/gpu.json") for n in STUDY], read("recompiled.json")


def validate(multicore, gpu_files, receipt):
    strict = archive(CONTROL)
    single = archive("apple-m1-full-draft16/nbody")
    sha = file_digest(SOURCE)
    check(sha, strict["mech_source_sha256"], "pinned Mech source")
    check(multicore["native_sha256"], strict["builds"]["strict"]["executable_sha256"], "C baseline")
    check(multicore["kernel"], "cpu", "CPU timing")
    check(multicore["workers"], 4, "CPU team")
    check(len(gpu_files), len(STUDY), "GPU sizes")
    for report in [multicore, *gpu_files]:
        for key in ("cpu","power","system","cfal"):
            check(report[key], strict[key], key)
        check(report["source"], SOURCE.name, "program name")
        check(report["source_sha256"], sha, "program hash")
    result = []
    for i, ((n,steps), ref, one, four, gpu, build) in enumerate(zip(
            STUDY.items(), strict["runs"], single["runs"], multicore["runs"],
            gpu_files, receipt["runs"], strict=True)):
        check([ref["n"],one["dataset"],four["n"],build["n"]], [n]*4, "CPU sizes")
        check(gpu["kernel"], "gpu", "Metal timing")
        for key in ("mech_revision","driver_sha256","host_sha256","arithmetic_sha256"):
            check(gpu[key], receipt[key], key)
        check(gpu["control_sha256"], file_digest(GPU/"NBody.metal"), "handwritten control")
        if dense_control(n):
            check(gpu["dense_host_sha256"], file_digest(GPU/"NBodyDense.swift"), "dense host")
            check(gpu["dense_control_sha256"], file_digest(GPU/"NBodyDense.metal"), "dense kernel")
        check(len(gpu["runs"]), 1, "one GPU size per file")
        metal = gpu["runs"][0]
        for key in ("pair_block","shaders","scratch"):
            check(metal[key], build[key], key)
        if metal["pair_block"] <= 0 or not 0 < metal["scratch"]["mech"] - 96*n - 4 <= 128 << 20:
            raise ValueError("missing or over-budget pair scratch")
        data, expected = make_item(ref)
        for cpus, row in [("1",one),("4",four)]:
            check(row["build"]["source_sha256"], sha, "compiled source")
            for key, value in build["cpu"][cpus].items():
                check(row["build"][key], value, f"{cpus} workers {key}")
            check(row["build"]["layout"]["workers"], int(cpus), "worker count")
        for key in ("steps","input_sha256","output_sha256"):
            check(one[key], expected[key], f"one worker {key}")
        check(one["native_sha256"], multicore["native_sha256"], "strict executable")
        check(one["ratio"], checked_time(one["native"][0]) / checked_time(one["mech"][0]),
              "archived single-worker ratio")
        frame = digest(array_cpu.frame(four["build"]["layout"], data))
        order = ["mech","native"][::(-1)**i]
        for row, sides in ((four,order + order[::-1]), (metal,order)):
            for key in ("n","steps","input_sha256","output_sha256"):
                check(row[key], expected[key], key)
            check(row["frame_sha256"], frame, "frame")
            check([c["side"] for c in row["launches"]], sides, "launch order")
            for c in row["launches"]:
                check(c["output_sha256"], ref["strict_sha256"], "strict trajectory")
                if checked_time(c["process_seconds"]) < checked_time(c["seconds"]):
                    raise ValueError("kernel time exceeds process time")
                if row is metal:
                    check(c["device"], strict["cpu"], "GPU device")
                    check(c["paired"], c["side"] == "mech", "paired schedule")
                    if c["submissions"] < 1:
                        raise ValueError("no GPU submissions")
        result.append([n,steps,one["ratio"],ratio(four["launches"]),ratio(metal["launches"]),
                       ratio(metal["launches"], "gpu_seconds")])
    return result


def write(data, out):
    rows = validate(*data)
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["bodies","steps","strict_over_mech_1_archived","strict_over_mech_4",
                "hand_metal_over_mech","hand_metal_over_mech_device_only"])
    w.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--recompile", type=lambda s: Path(s).resolve())
    args = parser.parse_args()
    if args.recompile:
        recompile(args.recompile, args.directory)
    write(load(args.directory), sys.stdout)
