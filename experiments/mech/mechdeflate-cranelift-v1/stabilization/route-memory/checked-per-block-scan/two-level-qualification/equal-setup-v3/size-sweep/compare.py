"""Join both scored size sweeps without sharing either C measurement."""
import csv
import json
from pathlib import Path
import sys

import routes

LABELS = ("serial", "threaded")
POLICIES = ("reuse", "fresh")


def load(directory):
    with (directory / "ledger.csv").open() as ledger:
        rows = list(csv.DictReader(ledger))
    result = {(r["case"], int(r["input_bytes"]), r["policy"]): r for r in rows}
    if len(rows) != 240 or len(result) != 240:
        raise ValueError("missing or duplicate measurement")
    return result


def totals(directory):
    # Four rotating roles, one call per batch. Never sum the medians.
    records = [[0] * 4 for _ in range(4)]
    for line in (directory / "raw.txt").read_text().splitlines():
        if not line.startswith("batch "):
            continue
        _, _, role, calls, _, elapsed, cpu, starts = map(int, line.split()[1:])
        row = records[role]
        row[0] += calls
        row[1] += elapsed
        row[2] += cpu
        row[3] = max(row[3], starts + 1)
    for role, (calls, elapsed, cpu, threads) in enumerate(records):
        if calls != 120 * 8:
            raise ValueError("incomplete sweep")
        actor = "Mech" if role < 2 else "C"
        yield f"| {actor} | {POLICIES[role % 2]} | {elapsed/1e6:.3f} | {cpu/1e6:.3f} | {threads} |"


def main(tag, historical):
    if routes.sha(historical.read_bytes()) != routes.LEDGER:
        raise ValueError("historical ledger changed")
    with historical.open() as source:
        previous = {(r["case"], int(r["input_bytes"]), r["policy"]): r
                    for r in csv.DictReader(source) if r["level"] == "6" and r["study"] == "size"}
    paths = [Path(f"m1-{label}-{tag}") for label in LABELS]
    pins = [json.loads(Path(f"{label}-{tag}.json").read_text())["build"] for label in LABELS]
    for name in ("machine", "os", "compiler", "cc", "rust", "sources", "shared"):
        if pins[0][name] != pins[1][name]:
            raise ValueError(f"changed {name}")
    serial, threaded = map(load, paths)
    if not serial.keys() == threaded.keys() == previous.keys():
        raise ValueError("different panels")
    out = Path(f"comparison-{tag}")
    out.mkdir()
    with (out / "all.csv").open("x") as f:
        writer = csv.writer(f, lineterminator="\n")
        measures = ("mech_ns", "mech_cpu_ns", "mech_threads", "c_ns", "c_cpu_ns", "c_threads", "ratio", "pass")
        writer.writerow(["file", "bytes", "policy", "route", "previous_mech_ns", "previous_c_ns", "previous_ratio",
                         *(f"{label}_{k}" for label in LABELS for k in measures), "threaded_minus_serial_ns",
                         "serial_minus_previous_ns", "threaded_minus_previous_ns"])
        for key in sorted(serial):
            left, right = serial[key], threaded[key]
            if left["route"] != right["route"]:
                raise ValueError("route witness changed")
            old = previous[key]
            if key[2] == "reuse" and old["B_ratio"] != left["historical_reuse_ratio"]:
                raise ValueError("incorrect historical reuse measurement")
            writer.writerow([*key, left["route"], old["B_mech_ns"], old["B_c_ns"], old["B_ratio"],
                             *(r[k] for r in (left, right) for k in measures),
                             float(right["mech_ns"]) - float(left["mech_ns"]),
                             *(float(r["mech_ns"]) - float(old["B_mech_ns"]) for r in (left, right))])
    lines = ["# Level 6 size sweep", "", "| Input bytes | Serial reuse | Threaded reuse | Serial fresh | Threaded fresh |",
             "|---:|---:|---:|---:|---:|"]
    for n in sorted({key[1] for key in serial}) + [None]:
        counts = []
        for policy in POLICIES:
            for run in (serial, threaded):
                rows = [r for (_, length, p), r in run.items() if p == policy and n in (None, length)]
                counts.append(f"{sum(r['pass'] == 'True' for r in rows)}/{len(rows)}")
        lines.append(f"| {n or 'All'} | " + " | ".join(counts) + " |")
    lines += ["", "[Every elapsed time, process CPU time, thread count and change](all.csv) uses a separate C measurement for each build and setup. Positive differences mean slower execution. Previous times come from qualification 04, column B, on the same bytes and setup policy. The old sampling protocol differs, so changes include run variation and protocol effects.",
              "", "Totals cover all 960 calls per row. Process CPU includes workers. Peak threads include the caller.",
              "", "| Configuration | Actor | Setup | Elapsed ms | CPU ms | Peak threads |", "|---|---|---|---:|---:|---:|"]
    for label, directory in zip(LABELS, paths):
        lines.extend(f"| {label} {r}" for r in totals(directory))
    host = pins[0]
    lines += ["", f"{host['machine']} · {host['os']} · {host['rust']} · {host['cc']}", "", "[Protocol](../SWEEP.md)"]
    for label, directory in zip(LABELS, paths):
        lines.append(f"* {label.title()} [build](../{label}-{tag}.json), [ledger](../{directory}/ledger.csv) and [raw batches](../{directory}/raw.txt)")
    (out / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
