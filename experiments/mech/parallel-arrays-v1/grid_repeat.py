"""Time NAS and both checked Mech workers in reverse orders, including class C."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from baseline_cpu import checked_time, run_c
from draft16_suite import archive, check
from grid_transfer_report import verify
from multigrid_order_check import vm_counters
from run import file_digest

ORDER = ("nas", "checked", "current")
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
        check([s["worker"] for s in samples], list(ORDER + ORDER[::-1]), "repeat order")
        total = dict.fromkeys(ORDER, 0.)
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
            total[key] += checked_time(s["seconds"])
        results[label] = (total["checked"] / total["current"], total["nas"] / total["current"])
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    for name in ("previous", "current", "nas"):
        parser.add_argument("--" + name, type=lambda path: Path(path).resolve())
    args = parser.parse_args()
    full, controls = (json.loads((args.folder / (name + ".json")).read_text())
                      for name in ("multigrid", "grid-controls"))
    verify(full, controls)
    path = args.folder / "order-repeat.json"
    if any((args.nas, args.current, args.previous)):
        if not all((args.nas, args.current, args.previous)):
            parser.error("provide both Mech workers and the NAS directory together")
        workers = {"current": args.current, "checked": args.previous}
        for key, exe in workers.items():
            check(file_digest(exe), controls["builds"][key]["worker_sha256"], "Mech worker")
        rows = []
        for case in full["runs"]:
            label = case["dataset"]
            workers["nas"] = args.nas / f"mg.{label}.x"
            check(file_digest(workers["nas"]), case["native_sha256"], "NAS binary")
            samples = []
            with tempfile.TemporaryDirectory(dir=args.folder) as tmp:
                for name in ORDER + ORDER[::-1]:
                    s = sample(name, workers[name], case, Path(tmp))
                    check(s["input_sha256"], case["input_sha256"], "repeat input")
                    samples.append(s)
                    print(label, name, s["vm_pages"], flush=True)
            rows.append(dict(dataset=label, samples=samples))
        verify_repeat(full, controls, rows)
        path.write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    ratios = verify_repeat(full, controls, json.loads(path.read_text()))
    for label, (previous, nas) in ratios.items():
        print(f"{label}  previous / Mech {previous:.3f}×  NAS / Mech {nas:.3f}×")


if __name__ == "__main__":
    main()
