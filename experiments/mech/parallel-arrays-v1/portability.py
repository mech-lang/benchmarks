"""Recalculate coverage independently from tables 5–8 and the Appendix A means."""
import csv
from decimal import Decimal
from pathlib import Path

LANGUAGES = ("accelerate", "apl", "dace", "futhark", "sac")
# Sections 5.3 and 9.7. The two attention targets even use different algorithms.
SEPARATE = {("dace", "nbody"), ("dace", "attention")}


def datasets(appendix=False):
    with Path(__file__).with_name("appendix.csv" if appendix else "study.csv").open(newline="") as data:
        return list(csv.DictReader(data))


def ratio(row, language, target):
    baseline = row[f"baseline_{target}"]
    value = row.get(f"{language}_{target}")
    if not baseline or not value:
        return None
    baseline, value = Decimal(baseline), Decimal(value)
    if not baseline.is_finite() or not value.is_finite() or baseline <= 0 or value <= 0:
        return None
    if row["unit"] == "s":
        return baseline / value
    if row["unit"] == "GFLOP/s":
        return value / baseline
    raise ValueError(row["unit"])


def score(row, language):
    """The weaker of the two ratios for one implementation on one dataset."""
    cpu = ratio(row, language, "cpu")
    gpu = ratio(row, language, "gpu")
    return None if cpu is None or gpu is None else min(cpu, gpu)


def per_target(rows):
    """Allow each individual machine and dataset to pick a different language."""
    for row in rows:
        for target in ("1c", "cpu", "gpu"):
            if row[f"baseline_{target}"]:
                scores = (ratio(row, language, target) for language in LANGUAGES)
                yield max(s for s in scores if s is not None)


def coverage(rows, *, allow_separate=False):
    result = {}
    for row in rows:
        if not row["baseline_cpu"] or not row["baseline_gpu"]:
            continue
        key = row["workload"], row["dataset"]
        if key in result:
            raise ValueError(f"duplicate dataset {key}")
        result[key] = {
            lang: ratio for lang in LANGUAGES
            if (allow_separate or (lang, row["workload"]) not in SEPARATE)
            and (ratio := score(row, lang)) is not None
        }
    return result


def report(rows):
    best = list(per_target(rows))
    print(f"Best per target   >80% {sum(s > Decimal('0.8') for s in best)}/{len(best)}"
          f"   >=100% {sum(s >= 1 for s in best)}/{len(best)}"
          f"   <50% {sum(s < Decimal('0.5') for s in best)}/{len(best)}")
    for allow in (False, True):
        scores = coverage(rows, allow_separate=allow)
        print("Separate implementations allowed" if allow else "Single source")
        for (workload, name), ratios in scores.items():
            winners = [lang for lang, value in ratios.items() if value >= Decimal("0.8")]
            print(f"  {workload:10} {name:10} {', '.join(winners) or '-'}")
        best = [max(entries.values(), default=0) for entries in scores.values()]
        print(f"  >=80% {sum(s >= Decimal('0.8') for s in best)}/{len(best)}"
              f"   >=100% {sum(s >= 1 for s in best)}/{len(best)}"
              f"   >100% {sum(s > 1 for s in best)}/{len(best)}")


def main():
    print("Tables 5–8")
    report(datasets())
    print("\nAppendix A means")
    report(datasets(appendix=True))
    for row in datasets():
        if not row["baseline_gpu"]:
            print(f"Excluded {row['workload']} {row['dataset']} (no GPU baseline)")


if __name__ == "__main__":
    main()
