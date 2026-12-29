"""Time NAS and both checked Mech workers in reverse orders, including class C."""
import argparse
import csv
import json
from math import fsum
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile

from baseline_cpu import checked_time, run_c
from draft16_suite import archive, check
from grid_transfer_report import verify
from multigrid_order_check import vm_counters
from run import file_digest

ORDER = ("nas", "checked", "current")
PAIR = ORDER + ORDER[::-1]
COUNTERS = {"Compressions", "Decompressions", "Swapins", "Swapouts"}


def sample(name, exe, case, folder):
    # Stream the existing file directly into each worker, avoiding a
    # second full copy of class C in the Python process.
    rhs = folder / "rhs.bin"
    sha = file_digest(exe)
    before = vm_counters()
    if name == "nas":
        out, _ = run_c(None, exe, [], 1, folder)
        if "VERIFICATION SUCCESSFUL" not in out:
            raise ValueError("NAS verification failed")
        line, = [s for s in out.splitlines() if "CFAL_TIME" in s]
        _, seconds, residual = line.split()
        peak = None
    else:
        with rhs.open("rb") as stream:
            out = subprocess.check_output([exe, str(case["n"]), str(case["steps"]), "1"],
                                          stdin=stream, cwd=folder, text=True, timeout=1800)
        _, seconds, residual, peak = out.split()
        peak = int(peak)
    after = vm_counters()
    return dict(worker=name, executable_sha256=sha, input_sha256=file_digest(rhs),
                seconds=checked_time(float(seconds)), result=float(residual).hex(), peak_bytes=peak,
                page_size=os.sysconf("SC_PAGE_SIZE"), vm_pages={k: after[k]-before[k] for k in before})


def verify_repeat(report, controls, rows):
    verify(report, controls)
    check(len(rows), len(report["runs"]), "repeat coverage")
    previous = archive(controls["previous_archive"] + "/multigrid")
    peaks = {r["dataset"]: r["peak_payload_bytes"] for r in previous["runs"]}
    results = {}
    for row, case in zip(rows, report["runs"], strict=True):
        label = case["dataset"]
        check(row["dataset"], label, "repeat class")
        samples = row["samples"]
        pairs = row.get("pairs", 1)
        if type(pairs) is not int or pairs < 1 or len(samples) != len(PAIR)*pairs:
            raise ValueError("incomplete launch pairs")
        check([s["worker"] for s in samples], list(PAIR)*pairs, "repeat order")
        times = {key: [] for key in ORDER}
        for s in samples:
            key = s["worker"]
            sha = case["native_sha256"] if key == "nas" else controls["builds"][key]["worker_sha256"]
            check(s["executable_sha256"], sha, "repeat binary")
            check(s["input_sha256"], case["input_sha256"], "repeat input")
            check(s["result"], case["reference" if key == "nas" else "residual"].hex(), "repeat residual")
            expected = {"nas": None, "current": case["peak_payload_bytes"], "checked": peaks[label]}
            check(s["peak_bytes"], expected[key], "array storage")
            check(s["page_size"], case["page_size"], "page size")
            check(set(s["vm_pages"]), COUNTERS, "memory counters")
            if not all(type(value) is int and value >= 0 for value in s["vm_pages"].values()):
                raise ValueError("invalid page count")
            times[key].append(checked_time(s["seconds"]))
        total = {key: fsum(values) for key, values in times.items()}
        results[label] = (total["checked"] / total["current"], total["nas"] / total["current"])
    return results


def summarize(report, controls, rows):
    """Keep the initial run separate and also show its effect on the pooled ratio."""
    ratios = verify_repeat(report, controls, rows)
    old = archive(controls["previous_archive"] + "/multigrid")
    for prior, case, row in zip(old["runs"], report["runs"], rows, strict=True):
        label = row["dataset"]
        checked, combined = ratios[label]
        current, nas = ([s["seconds"] for s in row["samples"] if s["worker"] == k]
                        for k in ("current", "nas"))
        paired = [n/m for n, m in zip(nas, current, strict=True)]
        yield dict(dataset=label, launches_per_worker=len(paired),
                   at_or_above_parity=sum(r >= 1 for r in paired),
                   nas_first=fsum(nas[::2])/fsum(current[::2]),
                   nas_last=fsum(nas[1::2])/fsum(current[1::2]),
                   nas_over_mech=combined, median_pair=median(paired),
                   previous_mech_over_mech=checked,
                   prior_nas_over_mech=prior["native"][0]*len(current)/fsum(current),
                   initial=case["ratio"],
                   including_initial=fsum(nas + case["native"])/fsum(current + case["mech"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--csv", action="store_true", help="write the verified ratio summary to stdout")
    parser.add_argument("--add-pairs", type=int, nargs="+", metavar="N",
                        help="extend an existing verified repeat by N order pairs per class, in input order")
    for name in ("previous", "current", "nas"):
        parser.add_argument("--" + name, type=lambda path: Path(path).resolve())
    args = parser.parse_args()
    full, controls = (json.loads((args.folder / (name + ".json")).read_text())
                      for name in ("multigrid", "grid-controls"))
    verify(full, controls)
    path = args.folder / "order-repeat.json"
    if any((args.nas, args.current, args.previous, args.add_pairs)):
        if not all((args.nas, args.current, args.previous)):
            parser.error("provide both Mech workers and the NAS directory together")
        workers = {"current": args.current, "checked": args.previous}
        for key, exe in workers.items():
            check(file_digest(exe), controls["builds"][key]["worker_sha256"], "Mech worker")
        if args.add_pairs:
            if (len(args.add_pairs) != len(full["runs"])
                    or min(args.add_pairs) < 0 or not any(args.add_pairs)):
                parser.error("give nonnegative counts and extend at least one input")
            rows = json.loads(path.read_text())
            verify_repeat(full, controls, rows)
            counts = args.add_pairs
        else:
            rows = [dict(dataset=r["dataset"], samples=[]) for r in full["runs"]]
            counts = [1]*len(rows)
        for case, row, count in zip(full["runs"], rows, counts, strict=True):
            if not count:
                continue
            label = case["dataset"]
            workers["nas"] = args.nas / f"mg.{label}.x"
            check(file_digest(workers["nas"]), case["native_sha256"], "NAS binary")
            samples = row["samples"]
            with tempfile.TemporaryDirectory(dir=args.folder) as tmp:
                for name in PAIR*count:
                    s = sample(name, workers[name], case, Path(tmp))
                    check(s["input_sha256"], case["input_sha256"], "repeat input")
                    samples.append(s)
                    print(label, name, s["vm_pages"], file=sys.stderr if args.csv else sys.stdout, flush=True)
            row["pairs"] = len(samples)//len(PAIR)
        verify_repeat(full, controls, rows)
        path.write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    rows = json.loads(path.read_text())
    if args.csv:
        summary = list(summarize(full, controls, rows))
        writer = csv.DictWriter(sys.stdout, fieldnames=summary[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(summary)
        return
    ratios = verify_repeat(full, controls, rows)
    for label, (previous, nas) in ratios.items():
        print(f"{label}  previous / Mech {previous:.3f}×  NAS / Mech {nas:.3f}×")


if __name__ == "__main__":
    main()
