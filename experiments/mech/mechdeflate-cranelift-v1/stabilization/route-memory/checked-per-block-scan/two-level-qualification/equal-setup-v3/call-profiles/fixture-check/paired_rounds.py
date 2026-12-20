"""Audit existing v3 records in paired rounds without changing any frozen score."""
import csv
from fractions import Fraction
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import qualify as q


def paired(walls):
    """Score the signed per-call difference. Swapping callers reverses its sign."""
    q.require(len(walls) > 0 and all(a > 0 and b > 0 for a, b in walls), "invalid batches")
    ratios = [Fraction(a, b) for a, b in walls]
    delta = median([a - b for a, b in walls])
    return {
        "rounds": len(walls),
        "mech_faster": sum(a < b for a, b in walls),
        "ties": sum(a == b for a, b in walls),
        "c_faster": sum(a > b for a, b in walls),
        "median_delta_ns": float(delta),
        "median_ratio": float(median(ratios)),
        "paired_pass": delta <= 0,
    }


def audit(path, full):
    # Re-run all v3 invariants including digests, timing role order, calls
    # and the preflight and postflight checks before using the raw timings.
    records = [r for r in q.inventory() if full or r["group"] != "silesia"]
    with (path / "ledger.csv").open() as ledger, (path / "raw.txt").open() as raw:
        saved = csv.DictReader(ledger)
        for item in records:
            packet = []

            def capture():
                for line in raw:
                    packet.append(line)
                    yield line

            replayed = list(q.replay_case(capture(), item))
            rounds = [{} for _ in range(item["rounds"])]
            for line in packet:
                tokens = line.split()
                if tokens[0] == "batch":
                    _, number, _, role, calls, _, elapsed, _, _ = tokens
                    rounds[int(number)][int(role)] = Fraction(int(elapsed), int(calls))
            for role, row in enumerate(replayed):
                q.require(next(saved) == {k: str(v) for k, v in row.items()}, "different ledger")
                times = [(batch[role], batch[role + 2]) for batch in rounds]
                yield dict(row, **paired(times))
        q.require(next(saved, None) is None and next(raw, None) is None, "trailing observations")


def write(path, rows, *, fields=None):
    with path.open("x") as f:
        writer = csv.DictWriter(f, fieldnames=fields or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(destination, labels):
    base = q.HERE / "results"
    paths = {"default17": base / "m1-nativedefault17", "tuned17": base / "m1-native17"}
    paths.update({label: HERE / label / "m1" for label in labels})
    rows = []
    counts = []
    for label, path in paths.items():
        full = path.parent == base
        run = [dict(build=label, **r) for r in audit(path, full)]
        rows.extend(run)
        for group, expected in q.GROUPS.items():
            if group == "silesia" and not full:
                continue
            for level in (6, 12):
                for policy in q.POLICIES:
                    data = [r for r in run if (r["group"], r["level"], r["policy"]) ==
                            (group, level, policy)]
                    q.require(len(data) == expected, "incomplete group")
                    counts.append(dict(build=label, level=level, group=group, policy=policy,
                                       cases=expected, original=sum(r["pass"] for r in data),
                                       paired=sum(r["paired_pass"] for r in data),
                                       both=sum(r["pass"] and r["paired_pass"] for r in data),
                                       majority=sum(r["mech_faster"] * 2 > r["rounds"] for r in data)))
    destination.mkdir()
    write(destination / "paired.csv", rows)
    write(destination / "counts.csv", counts)
    changed = [r for r in rows if r["paired_pass"] != r["pass"]]
    write(destination / "disagreements.csv", changed, fields=list(rows[0]))
    print(f"Replayed {len(rows)} scores. {len(changed)} different decisions.")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
