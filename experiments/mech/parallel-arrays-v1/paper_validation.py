"""Audit the M1 measurements and published CFAL ratios on their own hardware."""
import argparse
import csv
from decimal import Decimal
import io
import json
from pathlib import Path
from statistics import fmean

from attention_portability import paired_interval
from draft16_suite import check
from full_report import units
from paper_results import read_paper
from portability import LANGUAGES, coverage, datasets, ratio
from run import ROOT, file_digest
from validation_hull import rse
from validation_samples import SOURCES, STUDY, load

TARGETS = {"1c": ("one worker", "one core"), "cpu": ("four workers", "32 cores"),
           "gpu": ("Metal", "A30")}
EIGHTY = Decimal("0.8")


def counts(scores):
    scores = [Decimal(str(x)) for x in scores]
    return dict(total=len(scores), above_80=sum(x > EIGHTY for x in scores),
                at_least_100=sum(x >= 1 for x in scores), at_most_50=sum(x <= 0.5 for x in scores))


def best(row, target):
    values = {lang: ratio(row, lang, target) for lang in LANGUAGES}
    return max((v, lang) for lang, v in values.items() if v is not None)


def rounding_bounds(row, target):
    """Envelope for the fastest ratio if means were rounded to two decimals."""
    half = Decimal("0.005")
    base = Decimal(row["baseline_"+target])
    values = [Decimal(row[f"{lang}_{target}"]) for lang in LANGUAGES if row[f"{lang}_{target}"]]
    numerator, denominator = (base, min(values)) if row["unit"] == "s" else (max(values), base)
    return (numerator-half)/(denominator+half), (numerator+half)/(denominator-half)


def paper_rows():
    # This also validates the full archive of individual Appendix A statistics.
    cells = {(c["dataset"], c["target"], c["program"]): c for c in read_paper()}
    for short, row in zip(datasets(), datasets(True), strict=True):
        for field in ("workload", "dataset", "unit", "n", "steps", "d"):
            check(short[field], row[field], field)
        for target, (_, hardware) in TARGETS.items():
            if not row["baseline_"+target]:
                check((row["workload"], target), ("quickhull", "gpu"), "missing baseline")
                continue
            first, first_winner = best(short, target)
            value, winner = best(row, target)
            low, high = rounding_bounds(row, target)
            base, top = (cells[row["dataset"], target, k] for k in ("baseline", winner))
            yield dict(workload=row["workload"], dataset=row["dataset"], target=hardware,
                       unit=row["unit"], tables_winner=first_winner, tables_best=first,
                       appendix_winner=winner, winner_mean=top["mean"], winner_runs=top["runs"],
                       baseline_mean=base["mean"], baseline_runs=base["runs"], appendix_best=value,
                       rounding_min=low, rounding_max=high)


def has_precision(a, b):
    return min(len(a), len(b)) >= 10 and max(rse(a), rse(b)) < 0.03


def source_rows():
    for workload, name in SOURCES.items():
        path = ROOT/name
        lines = [s for s in path.read_text().splitlines() if s.strip() and not s.lstrip().startswith("--")]
        yield dict(workload=workload, source=name, lines=len(lines), sha256=file_digest(path))


def local_rows(samples):
    expected = {(row["dataset"], target) for row in datasets(True) for target in TARGETS
                if row["workload"] != "quickhull" or target == "1c"}
    check(set(samples), expected, "M1 measurements")
    for row in datasets(True):
        name = row["dataset"]
        for target, (hardware, _) in TARGETS.items():
            item = samples.get((name, target))
            record = dict(workload=row["workload"], dataset=name, target=hardware)
            if item is None:
                record.update(status="no GPU baseline" if target == "gpu" else "serial Mech only")
            else:
                m, b = item.mech, item.native
                mo, bo = item.observations()
                check(item.device_times is not None, target == "gpu", "GPU timestamps")
                md, bd = map(fmean, item.device_times) if item.device_times else (None, None)
                low, high = paired_interval(mo, bo) if len(mo) >= 4 else (None, None)
                # Use the nominal work per solve divided by mean wall time.
                # Also show the alternative arithmetic mean of per-call rates.
                mv, bv = units(row, fmean(m)), units(row, fmean(b))
                rates = [fmean(units(row, t) for t in ts) for ts in (m, b)]
                alternative = rates[0]/rates[1] if row["unit"] != "s" else item.ratio
                record.update(status="passes" if has_precision(m, b) else "preliminary",
                              baseline=item.baseline, calls_each=len(m), mech_s=fmean(m),
                              baseline_s=fmean(b), mech_rse=rse(m), baseline_rse=rse(b),
                              pairs=len(mo), grouped_mech_rse=rse(mo), grouped_baseline_rse=rse(bo),
                              grouped_precision=has_precision(mo, bo),
                              unit=row["unit"], mech_value=mv, baseline_value=bv,
                              ratio=item.ratio, ratio_low_95=low, ratio_high_95=high,
                              mean_rate_ratio=alternative,
                              mech_device_s=md, baseline_device_s=bd, device_ratio=bd/md if md else None,
                              mech_revision=item.revision)
            yield record


def paired_rows(samples):
    single, separate = [coverage(datasets(True), allow_separate=v) for v in (False, True)]
    for (workload, name), languages in single.items():
        cpu, gpu = samples[name, "cpu"], samples[name, "gpu"]
        qualified = all(has_precision(x.mech, x.native) for x in (cpu, gpu))
        grouped = all(has_precision(*x.observations()) for x in (cpu, gpu))
        eligible = separate[workload, name]
        yield dict(workload=workload, dataset=name, m1_cpu=cpu.ratio, m1_gpu=gpu.ratio,
                   m1_weaker=min(cpu.ratio, gpu.ratio), both_pass_precision=qualified,
                   both_pass_grouped_precision=grouped,
                   paper_single_winner=max(languages, key=languages.get),
                   paper_best_single=max(languages.values()),
                   paper_any_winner=max(eligible, key=eligible.get), paper_best_any=max(eligible.values()))


def paired_counts(scores):
    scores = [Decimal(str(x)) for x in scores]
    return dict(total=len(scores), at_least_80=sum(x >= EIGHTY for x in scores),
                at_least_100=sum(x >= 1 for x in scores))


def metal_change(previous, samples):
    """Wall and command-buffer time in each matched ten-call campaign."""
    for key, before in previous.items():
        for version, item in (("before", before), ("after", samples[key])):
            mech, hand = fmean(item.mech), fmean(item.native)
            md, hd = map(fmean, item.device_times)
            low, high = paired_interval(*item.observations())
            # GPU orders alternate, with B starting in the opposite order.
            first = int(key[0] == "B")
            orders = [fmean(item.native[i::2])/fmean(item.mech[i::2]) for i in (first, 1-first)]
            yield dict(dataset=key[0], version=version, calls_each=len(item.mech),
                       mech_s=mech, hand_s=hand, mech_device_s=md, hand_device_s=hd,
                       mech_outside_s=mech-md, hand_outside_s=hand-hd,
                       ratio=item.ratio, low_95=low, high_95=high,
                       mech_first=orders[0], hand_first=orders[1],
                       mech_rse=rse(item.mech), hand_rse=rse(item.native),
                       passes=has_precision(item.mech, item.native), mech_revision=item.revision)


def summary(paper, local, pairs):
    measured = [r for r in local if "ratio" in r]
    precise = [r for r in measured if r["status"] == "passes"]
    return dict(paper_tables=counts([r["tables_best"] for r in paper]),
                paper_appendix=counts([r["appendix_best"] for r in paper]),
                m1_measured=counts([r["ratio"] for r in measured]),
                m1_precision=counts([r["ratio"] for r in precise]),
                m1_grouped_precision=counts([r["ratio"] for r in measured if r["grouped_precision"]]),
                m1_mean_rates=counts([r["mean_rate_ratio"] for r in measured]),
                paper_single_source=paired_counts([r["paper_best_single"] for r in pairs]),
                paper_allow_separate=paired_counts([r["paper_best_any"] for r in pairs]),
                m1_pairs=paired_counts([r["m1_weaker"] for r in pairs]),
                m1_pairs_precision=paired_counts([r["m1_weaker"] for r in pairs
                                                  if r["both_pass_precision"]]),
                m1_pairs_grouped_precision=paired_counts([r["m1_weaker"] for r in pairs
                                                          if r["both_pass_grouped_precision"]]))


def table(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: format(v, ".12g") if isinstance(v, (Decimal, float)) else v
                         for k, v in row.items()})
    return out.getvalue()


def render(folder):
    samples, sensitivity, previous = load(folder)
    paper, local, pairs = list(paper_rows()), list(local_rows(samples)), list(paired_rows(samples))
    totals = summary(paper, local, pairs)
    return {"sources.csv": table(list(source_rows())), "paper.csv": table(paper),
            "m1.csv": table(local), "paired.csv": table(pairs), "sensitivity.csv": table(sensitivity),
            "metal.csv": table(list(metal_change(previous, samples))),
            "summary.json": json.dumps(totals, indent=2)+"\n"}


def verify(folder, write=False):
    files = render(folder)
    for name, content in files.items():
        path = folder/name
        if write:
            path.write_text(content)
        elif path.read_text() != content:
            raise ValueError(f"stale or changed {path}")
    return files["summary.json"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=STUDY)
    parser.add_argument("--write", action="store_true", help="regenerate derived summaries")
    args = parser.parse_args()
    print(verify(args.folder, args.write), end="")
