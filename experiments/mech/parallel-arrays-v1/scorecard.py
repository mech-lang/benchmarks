"""Report each implementation separately, keeping unmatched hardware out of paper scores."""
import argparse
import csv
import json
import math
import statistics
from decimal import Decimal
from pathlib import Path

from portability import SEPARATE, datasets, ratio, score

NAMES = dict(mech="Mech", accelerate="Accelerate", apl="APL", dace="DaCe",
             futhark="Futhark", sac="SaC")
TARGETS = ("1c", "cpu", "gpu")
CUTOFF = Decimal("0.80")


def measurements(rows, language):
    if language not in NAMES:
        raise ValueError(language)
    seen = set()
    for row in rows:
        key = row["workload"], row["dataset"]
        if key in seen:
            raise ValueError(f"duplicate case {key}")
        seen.add(key)
        values = {t: ratio(row, language, t) for t in TARGETS}
        weaker = score(row, language)
        if not row["baseline_gpu"]:
            reason = "no GPU baseline"
        elif (language, key[0]) in SEPARATE:
            reason = "separate sources"
        elif weaker is None:
            reason = "missing measurement"
        else:
            reason = "paired"
        yield dict(language=NAMES[language], workload=key[0], dataset=key[1], **values,
                   single_source=weaker if reason == "paired" else None,
                   including_separate=weaker, disposition=reason)


def totals(cells, key):
    data = [c[key] for c in cells if c[key] is not None]
    return (len(data), sum(v >= CUTOFF for v in data),
            sum(v >= 1 for v in data), sum(v > 1 for v in data))


def table(names, cells, key, lines):
    for name in names:
        n, at80, at100, over100 = totals(cells[name], key)
        counts = [at80, at100, over100] if n else ["—"] * 3
        lines.append(f"| {NAMES[name]} | {n}/10 | " + " | ".join(map(str, counts)) + " |")


def vs_futhark(row, lang, target):
    # Even where the study has no conventional baseline (GPU Quickhull),
    # two published times on the same machine can still be compared.
    return ratio({**row, f"baseline_{target}": row[f"futhark_{target}"]}, lang, target)


def published_relative(rows, directory):
    lines = ["# Published speeds relative to Futhark", "",
             "Futhark = 1.000× on each dataset and machine. Higher is faster.",
             "A dash means the paper gives no measurement. Mech has a separate",
             "[Apple M1 comparison](mech.md). The figures here use the [Appendix A",
             "means](../../appendix.csv) from the [paper](https://doi.org/10.1016/j.jpdc.2026.105375)."]
    for target, title in zip(TARGETS, ("One CPU core", "32 CPU cores", "A30 GPU")):
        lines += ["", "## " + title, "",
                  "| Dataset | " + " | ".join(list(NAMES.values())[1:]) + " |",
                  "|---|" + "---:|" * (len(NAMES)-1)]
        for r in rows:
            values = [vs_futhark(r, lang, target) for lang in NAMES if lang != "mech"]
            label = r["workload"] + " " + r["dataset"]
            lines.append(f"| {label} | " + " | ".join(
                f"{v:.3f}×" if v is not None else "—" for v in values) + " |")
    (directory / "published-relative.md").write_text("\n".join(lines) + "\n")


def local_relative(directory):
    def read(name):
        return json.loads((directory / name).read_text())

    def record(label, file, mech, ref, samples):
        if any(not math.isfinite(t) or t <= 0 for t in (mech, ref)):
            raise ValueError("invalid timing")
        detail.append(dict(case=label, evidence=file, samples=samples, mech_seconds=mech,
                           futhark_seconds=ref, mech_relative_speed=ref/mech))
        speed = format(ref/mech, ".3f" if ref/mech >= 1 else ".4g")
        return f"| [{label}]({file}) | {mech:.6g} | {ref:.6g} | **{speed}×** |"

    detail = []
    lines = ["# Mech on Apple M1", "",
             "**Futhark = 1.000×** for each row. Higher is faster. Divide Futhark seconds",
             "by Mech seconds. Click a case for raw observations. The [run notes](README.md)",
             "describe the compiler paths, numerical checks and remaining limitations.", "",
             "## Full N-body programs", "",
             "The five-body row uses median process time over seven runs. Each CFAL row",
             "is one cold call per implementation with four workers each. The repeats",
             "use the rebuilt compiler and reverse the order of the three datasets.",
             "Mech generates the arithmetic. A Rust host schedules the tiles. We checked",
             "every final position against Futhark and excluded failed calls from timing.", "",
             "| Case | Mech seconds | Futhark seconds | Mech speed |",
             "|---|---:|---:|---:|"]
    if (directory / "five.json").exists():
        t = read("five.json")["median_seconds"]
        lines.append(record("Benchmark Game, 5 × 50,000,000", "five.json", t["mech"], t["futhark"], 7))
    for name in ("dest-1000", "dest-10000", "dest-100000",
                 "repeat-1000", "repeat-10000", "repeat-100000",
                 "multi-1k", "multi-10k", "multi-100k", "multi-100k-fast"):
        file = name + ".json"
        if not (directory / file).exists():
            continue
        data = read(file)
        if data["workers"] != 4 or len(data["futhark_multicore_samples_seconds"]) != 1:
            raise ValueError(f"unexpected comparison protocol in {file}")
        for row in data["runs"]:
            axis = data.get("schedule", "source")
            label = f"CFAL {data['n']:,} × {data['steps']:,}, {axis} SIMD, {row['profile']}"
            if name.startswith("repeat-"):
                label += " (repeat)"
            if row["status"] != "passed":
                lines.append(f"| [{label}]({file}) | — | — | failed validation |")
            else:
                lines.append(record(label, file, row["mean_seconds"],
                                    statistics.mean(data["futhark_multicore_samples_seconds"]),
                                    len(row["samples_seconds"])))
    lines += ["", "## Smaller CPU comparisons", "",
              "Each row compares mean warm times on the same input. The checked and compact",
              "paths use 15 samples. Source SIMD uses 25. Destination and symmetric SIMD use 35.",
              "Single-worker rows use Futhark C.",
              "Four-worker rows use Futhark multicore. No local row contributes a GPU pair.", "",
              "| Program and input | Mech seconds | Futhark seconds | Mech speed |",
              "|---|---:|---:|---:|"]
    for file in ("destinations.json", "dest-1k-3.json", "symmetric.json", "fused.json",
                 "multi-1k-3.json", "compact.json", "local.json"):
        if not (directory / file).exists():
            continue
        data = read(file)
        for row in data["runs"]:
            if row["status"] != "passed" or "mech_relative_speed" not in row:
                continue
            if file in ("multi-1k-3.json", "dest-1k-3.json"):
                axis = data.get("schedule", "source").capitalize()
                label = f"{axis} SIMD {row['profile']}, {data['workers']} workers, {data['n']:,} × {data['steps']}"
                ref = statistics.mean(data["futhark_multicore_samples_seconds"])
            else:
                ref = row["futhark_c_mean_seconds"]
                if file in ("fused.json", "destinations.json", "symmetric.json"):
                    axis = data.get("schedule", "source").capitalize()
                    label = f"{axis} SIMD {row['profile']}, 1 worker, 1,000 × 3"
                else:
                    mode = "Checked" if file == "local.json" else "Compact"
                    label = f"{mode} {row['program']}, {row['case']}"
                    if row["kernel"] == "attention" and file == "compact.json":
                        label += " (FP64 control)"
            lines.append(record(label, file, row["mean_seconds"], ref, len(row["samples_seconds"])))
    lines += ["", "See [all five published languages relative to Futhark](published-relative.md)",
              "and [CPU/GPU portability against the optimized baselines](scorecard.md)."]
    (directory / "mech.md").write_text("\n".join(lines) + "\n")
    with (directory / "local-ratios.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(detail[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(detail)


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    rows = datasets(appendix=True)
    published_relative(rows, directory)
    if (directory / "five.json").exists():
        local_relative(directory)
    if len(rows) != 13 or sum(bool(row["baseline_gpu"]) for row in rows) != 10:
        raise ValueError("unexpected study grid")
    cells = {language: list(measurements(rows, language)) for language in NAMES}
    with (directory / "scores.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(cells["mech"][0]), lineterminator="\n")
        writer.writeheader()
        for cases in cells.values():
            writer.writerows(cases)
    lines = [
        "# Single-source performance portability", "",
        "See [Mech relative to Futhark](mech.md) and [the five published languages](published-relative.md)",
        "for comparisons with Futhark set to 1.000×.", "",
        "For each dataset, take the lower of the 32-core and GPU speeds relative to their",
        "respective optimized baselines. Both must clear the cutoff with the same source.",
        "The ten opportunities are three N-body, three MultiGrid and four attention cases.",
        "Quickhull contributes three CPU cases to the individual target counts below.", "",
        "The [paper](https://doi.org/10.1016/j.jpdc.2026.105375) supplies the [Appendix A",
        "means](../../appendix.csv). This analysis uses the 32-core EPYC and A30 results.",
        "A dash means no eligible paired measurements. Counts are demonstrated successes",
        "out of ten opportunities. Missing measurements have no numerical speed.",
        "Local Apple M1 trials appear in the [run report](README.md) separately.", "",
        "| Language | Measured pairs | ≥80% | ≥100% | >100% |",
        "|---|---:|---:|---:|---:|",
    ]
    table(NAMES, cells, "single_source", lines)
    lines += ["", "## Individual targets", "",
              "Each cell gives successes at ≥80% divided by available measurements.",
              "A dash indicates zero measurements on that target.", "",
              "| Language | 1 core | 32 cores | GPU | All targets |",
              "|---|---:|---:|---:|---:|"]
    for name, data in cells.items():
        counts = [totals(data, t)[:2] for t in TARGETS]
        counts.append(tuple(sum(c[i] for c in counts) for i in (0, 1)))
        fields = [f"{ok}/{n}" if n else "—" for n, ok in counts]
        lines.append(f"| {NAMES[name]} | " + " | ".join(fields) + " |")
    lines += ["", "## Dataset detail", "",
              "Each entry is the weaker of the two speeds, as a percentage of baseline.",
              "The [full CSV](scores.csv) also contains each individual target, including",
              "Quickhull. The CSV uses ratios, so 1 means parity. Runtime ratios for",
              "Quickhull invert elapsed seconds. Other rows divide throughput by baseline.",
              "", "| Dataset | " + " | ".join(NAMES.values()) + " |", "|---|" + "---:|"*len(NAMES)]
    for i, row in enumerate(rows):
        if row["baseline_gpu"]:
            values = [cells[name][i]["single_source"] for name in NAMES]
            label = row["workload"] + " " + row["dataset"]
            lines.append(f"| {label} | " + " | ".join(
                f"{100*v:.2f}%" if v is not None else "—" for v in values) + " |")
    lines += ["", "## Allowing different CPU and GPU programs", "",
              "DaCe uses separate programs for N-body and attention. Only its results change.",
              "", "| Language | Measured pairs | ≥80% | ≥100% | >100% |",
              "|---|---:|---:|---:|---:|"]
    table(["dace"], cells, "including_separate", lines)
    (directory / "scorecard.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    generate(parser.parse_args().directory)
