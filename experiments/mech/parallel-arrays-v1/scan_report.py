"""Check ordered outputs before comparing either the fresh or the fixed controls."""
import json
from statistics import mean

from baseline_cpu import checked_time
from baseline_report import verify
from hull_order_check import BASELINE
from nbody_report import STUDY
from run import ROOT, file_digest

ARCHIVE = ROOT / "results/apple-m1-ordered-scans"


def elapsed(samples):
    if len(samples) != 2:
        raise ValueError("need two timed samples")
    return mean(map(checked_time, samples))


def same_machine(current, old):
    if any(current[k] != old[k] for k in ("kernel", "cfal", "power", "workers", "system", "cpu")):
        raise ValueError("unmatched machine, inputs or team")


def hull_table(data):
    old = json.loads(BASELINE.read_text())
    same_machine(data, old)
    if (data["baseline_sha256"] != file_digest(BASELINE)
            or data["executable_sha256"] != old["executable_sha256"]
            or any(data["build"][k] != old["build"][k] for k in ("source_sha256", "host_sha256"))
            or len(data["runs"]) != 2 * len(old["runs"])):
        raise ValueError("unmatched reference or source")
    lines = [
        "| Points | Vertices | Prior Mech s | Mech s | Speedup | PBBS s | Mech / PBBS | Mech / earlier PBBS |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ref in old["runs"]:
        name = ref["dataset"]
        verify("quickhull", old, ref, "optimized")
        times = {"mech": [], "pbbs": []}
        runs = [r for r in data["runs"] if r["dataset"] == name]
        for row, order in zip(runs, [["pbbs", "mech"], ["mech", "pbbs"]], strict=True):
            if (row["n"] != ref["n"] or row["input_sha256"] != ref["input_sha256"]
                    or [c["program"] for c in row["calls"]] != order):
                raise ValueError("wrong point set or run order")
            for call in row["calls"]:
                if call["ordered_sha256"] != ref["optimized_sha256"]:
                    raise ValueError("vertices differ")
                if call["program"] == "mech":
                    checked_time(call["warmup"])
                    if call["peak_bytes"] != ref["peak_payload_bytes"]:
                        raise ValueError("changed peak builder payload")
                times[call["program"]].append(elapsed(call["seconds"]))
        before = elapsed(ref["mech"])
        mech, pbbs = mean(times["mech"]), mean(times["pbbs"])
        fixed = elapsed(ref["optimized"])
        lines.append(f"| {name} | {ref['optimized_count']:,} | {before:.3f} | {mech:.3f} | "
                     f"{before/mech:.2f}× | {pbbs:.3f} | {mech/pbbs:.3f}× | {mech/fixed:.3f}× |")
    return "\n".join(lines)


def body_table(data):
    old = json.loads((BASELINE.parent / "nbody.json").read_text())
    same_machine(data, old)
    if (data["source_sha256"] != old["source_sha256"] or data["gcc"] != old["gcc"]
            or data["builds"] != old["builds"]
            or [(r["n"], r["steps"]) for r in data["runs"]] != list(STUDY.items())):
        raise ValueError("different program or workload")
    lines = [
        "| Bodies | Prior Mech s | Mech s | Speedup | Strict C s | Mech / strict | Fast C s | Mech / fast | Mech / earlier fast | Fast C result |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for ref, row in zip(old["runs"], data["runs"], strict=True):
        if any(row["objects"][k] != ref["objects"][k] for k in ("reduce", "update")):
            raise ValueError("different ordinary stream or pointwise update")
        status = verify("nbody", data, row, "optimized")
        if (verify("nbody", data, row, "strict") != "exact"
                or row["input_sha256"] != ref["input_sha256"]
                or row["mech_sha256"] != ref["mech_sha256"]
                or row["strict_sha256"] != ref["strict_sha256"]):
            raise ValueError("changed input or strict trajectory")
        before = elapsed(ref["mech"])
        mech, fast, strict = (elapsed(row[k]) for k in ("mech", "optimized", "strict"))
        fixed = elapsed(ref["optimized"])
        lines.append(f"| {row['n']:,} | {before:.3f} | {mech:.3f} | {before/mech:.2f}× | "
                     f"{strict:.3f} | {mech/strict:.3f}× | {fast:.3f} | {mech/fast:.3f}× | "
                     f"{mech/fixed:.3f}× | {status} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(hull_table(json.loads((ARCHIVE / "quickhull.json").read_text())))
    print()
    print(body_table(json.loads((ARCHIVE / "nbody.json").read_text())))
