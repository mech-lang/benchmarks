"""Reproduce the matched retest report, including both directions of change."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "call-profiles"))
from compare_candidates import index, totals, KEY, VALUES


def compare(before, previous, tuned, default, output, plan=None):
    inputs = dict(before=before, previous=previous, tuned=tuned, default=default)
    records = {label: index(path) for label, path in inputs.items()}
    reference = records["before"]
    if any(rows.keys() != reference.keys() for rows in records.values()):
        raise ValueError("missing pairs or wrong input identities")
    output.mkdir()
    with (output / "all.csv").open("x") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow([*KEY, *(f"{k}_{col}" for k in inputs for col in VALUES),
                         *(f"tuned_minus_{k}_{actor}_ns" for k in ("before", "previous", "default")
                           for actor in ("mech", "c"))])
        for key in reference:
            writer.writerow([*key, *(rows[key][col] for rows in records.values() for col in VALUES),
                             *(float(records["tuned"][key][col])-float(records[k][key][col])
                               for k in ("before", "previous", "default") for col in ("mech_ns", "c_ns"))])
    with (output / "totals.csv").open("x") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["build", "actor", "policy", "calls", "elapsed_ns", "process_cpu_ns", "worker_starts"])
        for k, path in inputs.items():
            for role, counts in enumerate(totals(path)):
                writer.writerow([k, "Mech" if role < 2 else "libdeflate",
                                 "fresh" if role % 2 else "reuse", *counts])
    with (output / "README.md").open("x") as out:
        def emit(text=""):
            print(text, file=out)
        def count(label, lv, panel, policy):
            items = [r for r in records[label].values() if (r["level"], r["group"], r["policy"]) == (lv, panel, policy)]
            expected = 81 if panel == "fixtures" else 12
            if len(items) != expected:
                raise ValueError("incomplete panel")
            return sum(r["pass"] == "True" for r in items)

        emit("# Same compiler with default and tuned settings on Apple M1")
        emit()
        emit("| Level | Setup | Default fixtures | Tuned fixtures | Default files | Tuned files |")
        emit("|---|---|---:|---:|---:|---:|")
        for lv in ("6", "12"):
            for policy in ("reuse", "fresh"):
                scores = [f"{count(k, lv, panel, policy)}/{size}" for panel, size in (("fixtures",81), ("silesia",12))
                          for k in ("default", "tuned")]
                emit(f"| {lv} | {policy} | " + " | ".join(scores) + " |")
        emit()
        for name in ("tuned", "default"):
            passed = sum(r["pass"] == "True" for r in records[name].values() if r["group"] != "alternating")
            emit(f'The [{name} run](../../results/{inputs[name].name}/README.md) passed {passed} of 372 comparisons.')
        emit()
        freeze = ("The [plan](../proof-10/PLAN.md) freezes both builds at ea394ed77b."
                  if plan is None else f"The [plan](../{plan.name}/PLAN.md) freezes both builds.")
        emit(freeze + " [All 376 matched rows](all.csv) include the "
             "four changing-length controls, both C peers, elapsed time, process CPU and thread counts. [Totals](totals.csv) "
             "sum the measured intervals over all batches, including those controls. Each setup mode has its own C measurement.")
        emit()
        if plan is None:
            emit("Before is the earlier last-observation predictor in candidate 3. Previous is the first source-derived predictor "
                 "in 6b. Each comparison with an older build also includes other compiler changes and schedule variation. "
                 "The two new runs used the same independent runtime link procedure. [The original 3 to 6b changes](../comparison-6b/README.md) "
                 "and [separate page diagnostics](../feedback-10/README.md) are retained.")
        else:
            emit(f"Before is [the original reference](../../results/{before.name}/README.md). "
                 f"Previous is [the preceding tuned measurement](../../results/{previous.name}/README.md). "
                 "The two new builds use the same runtime link procedure. Comparisons with earlier builds include "
                 "other compiler changes and run variation. Reference output checks and raw replay are independent of timings.")
        emit()
        emit("Each cell reports median elapsed milliseconds, process CPU milliseconds including workers, and threads including the caller. "
             "The last three columns give tuned minus the named reference in elapsed milliseconds. Positive changes mean slower.")
        def fmt(row, side):
            return (f'{float(row[side+"_ns"])/1e6:.3f} / {float(row[side+"_cpu_ns"])/1e6:.3f} / '
                    f'{float(row[side+"_threads"]):g}')
        for lv in ("6","12"):
            for policy in ("reuse","fresh"):
                emit()
                emit(f"## Level {lv}, {policy}")
                emit()
                emit("| File | Default | C paired with default | Tuned | C paired with tuned | Δ before | Δ previous | Δ default |")
                emit("|---|---:|---:|---:|---:|---:|---:|---:|")
                for key, r in reference.items():
                    if (r["level"], r["group"], r["policy"]) != (lv, "silesia", policy):
                        continue
                    cells = [fmt(records[k][key], side) for k in ("default", "tuned") for side in ("mech", "c")]
                    now = float(records["tuned"][key]["mech_ns"])
                    diff = [f'{(now - float(records[k][key]["mech_ns"]))/1e6:+.3f}' for k in ("before","previous","default")]
                    emit("| " + " | ".join([r["case"], *cells, *diff]) + " |")


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))
