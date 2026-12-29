"""Report each implementation separately, keeping unmatched hardware out of paper scores."""
import argparse
import csv
import json
import statistics
from decimal import Decimal
from pathlib import Path

from compare_schedules import ORDER, matched_nbody
from nbody_report import STUDY, generate_m1, relative_speed
from upstream import PROGRAMS
from portability import SEPARATE, datasets, ratio, score

NAMES = dict(mech="Mech", accelerate="Accelerate", apl="APL", dace="DaCe",
             futhark="Futhark", sac="SaC")
TARGETS = ("1c", "cpu", "gpu")
CUTOFF = Decimal("0.80")
SHORT_MULTICORE = {"array-1k-3.json": "auto", "array-1k-3-repeat.json": "auto",
                   "dest-1k-3.json": "destination", "multi-1k-3.json": "source"}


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


def published_raw(rows, directory):
    lines = ["# Published measurements", "",
             "These are the paper's original units for the EPYC CPU and A30 GPU.",
             "There is no Mech run on those machines. [Local M1 speeds](nbody-m1.md)",
             "use only measurements from this computer, with Mech at 1.000×.",
             "A dash means the paper gives no measurement. See [Appendix A](../../appendix.csv)",
             "of the [paper](https://doi.org/10.1016/j.jpdc.2026.105375)."]
    for target, title in zip(TARGETS, ("One CPU core", "32 CPU cores", "A30 GPU")):
        lines += ["", "## " + title, "",
                  "| Dataset | Unit | " + " | ".join(list(NAMES.values())[1:]) + " |",
                  "|---|---|" + "---:|" * (len(NAMES)-1)]
        for r in rows:
            values = [r[f"{lang}_{target}"] or "—" for lang in NAMES if lang != "mech"]
            label = r["workload"] + " " + r["dataset"]
            lines.append(f"| {label} | {r['unit']} | " + " | ".join(values) + " |")
    (directory / "published-relative.md").write_text("\n".join(lines) + "\n")


def trial_samples(run, calls):
    """Return the two schedules separately, after checking each timed batch."""
    trials = run["trials"]
    if tuple(t["schedule"] for t in trials) != ORDER:
        raise ValueError("wrong schedule order")
    samples = {"manual": [], "auto": []}
    for t in trials:
        if len(t["samples_seconds"]) != calls:
            raise ValueError("wrong trial size")
        for seconds in t["samples_seconds"]:
            relative_speed(seconds, 1)
            samples[t["schedule"]].append(seconds)
    return samples["manual"], samples["auto"]


def schedule_comparison(directory, read):
    """Compare only matched old and new Mech results, separate from other languages."""
    lines = []

    def record(case, before, after):
        old, new = statistics.mean(before), statistics.mean(after)
        lines.append(f"| {case} | {len(before)} | {old:.5f} | {new:.5f} | 1.000× | {relative_speed(new,old):.3f}× |")

    for n in STUDY:
        names = [f"{prefix}-{n}.json" for prefix in ("dest","repeat","array-first","array")]
        if not all((directory / name).exists() for name in names):
            continue
        old, repeat, first, new = map(read,names)
        times = []
        for data, mode in ((old, "manual"), (repeat, "manual"), (first, "auto"), (new, "auto")):
            row = matched_nbody(data, n, new["system"], new["input_sha256"], mode)
            if row["output_sha256"] != new["reference_output_sha256"]:
                raise ValueError("inconsistent N-body comparison")
            elapsed, = row["samples_seconds"]
            times.append(elapsed)
        record(f"N-body {n:,}",times[:2],times[2:])

    if (directory / "array-nbody-recheck.json").exists():
        recheck = read("array-nbody-recheck.json")
        if ([r["n"] for r in recheck["runs"]] != list(STUDY)
                or recheck["profile"] != "strict" or recheck["workers"] != 4
                or recheck["timing"] != "single cold call"):
            raise ValueError("wrong N-body repeat protocol")
        for run in recheck["runs"]:
            n = run["n"]
            for mode, prefix in (("manual", "repeat"), ("auto", "array")):
                data = read(f"{prefix}-{n}.json")
                row = matched_nbody(data, n, recheck["system"], run["input_sha256"], mode)
                if run["steps"] != STUDY[n] or row["output_sha256"] != run["output_sha256"]:
                    raise ValueError("unmatched N-body repeat")
            record(f"[N-body {n:,} repeat](array-nbody-recheck.json)", *trial_samples(run, 1))

    if all((directory / name).exists() for name in ("packed-full.json","array-attention-full.json")):
        old, new = read("packed-full.json"), read("array-attention-full.json")
        for r in new["runs"]:
            prior, = [x for x in old["runs"] if x["case"] == r["case"]]
            if (old["system"] != new["system"] or old["threads"] != new["threads"]
                    or any(prior[k] != r[k] for k in ("shape","input_sha256","output_sha256","archive_input_sha256"))
                    or prior["status"] != "passed" or r["status"] != "passed"
                    or len(prior["samples_seconds"]) != len(r["samples_seconds"])):
                raise ValueError("inconsistent Attention comparison")
            n, d = r["shape"]
            record(f"Attention {n:,} × {d}",prior["samples_seconds"],r["samples_seconds"])
        if (directory / "array-recheck.json").exists():
            recheck = read("array-recheck.json")
            for trial in recheck["runs"]:
                target, = [x for x in new["runs"] if x["case"] == trial["case"]]
                if (recheck["system"] != new["system"] or recheck["workers"] != new["threads"]
                        or recheck["driver_sha256"] != new["driver_sha256"]
                        or recheck["manual_driver_sha256"] != old["driver_sha256"]
                        or any(trial[k] != target[k] for k in ("input_sha256", "output_sha256"))):
                    raise ValueError("unmatched repeat")
                n, d = target["shape"]
                record(f"[Attention {n:,} × {d} repeat](array-recheck.json)", *trial_samples(trial, 3))
    if not lines:
        return []
    return ["## Original Mech programs versus handwritten schedules", "",
            "Auto uses the original Mech programs. The old schedules included 148 lines of Rust.",
            "Repeat rows reverse the order for the second comparison and stay separate from the initial calls.",
            "Seconds are means. Calls are per schedule. The last column divides auto seconds by manual seconds.",
            "A value below 1 means the old schedule was slower. The [run notes](README.md) describe the controls.", "",
            "| Input | Calls | Manual seconds | Auto seconds | Mech auto | Mech manual |",
            "|---|---:|---:|---:|---:|---:|", *lines, ""]


def local_relative(directory):
    def read(name):
        return json.loads((directory / name).read_text())

    def record(label, file, mech, ref, samples):
        speed = relative_speed(mech, ref)
        detail.append(dict(case=label, evidence=file, samples=samples, mech_seconds=mech,
                           futhark_seconds=ref, mech_relative_to_mech=1.0,
                           futhark_relative_to_mech=speed))
        display = format(speed, ".3f" if speed >= 0.1 else ".4g")
        return f"| [{label}]({file}) | {mech:.6g} | {ref:.6g} | 1.000× | **{display}×** |"

    detail = []
    lines = ["# Mech on Apple M1", "",
             "[All N-body languages on the M1](nbody-m1.md)", "",
             "**Mech = 1.000×** for each row. Higher is faster. Divide Mech seconds",
             "by the comparison program's seconds. The [run notes](README.md) describe timing and validation.",
             "Futhark supplies the reference on this page. See the separate",
             "[optimized CPU baseline runs](../apple-m1-baselines/comparison.md) and [full dataset coverage](../../README.md#what-ran-on-the-apple-m1).", "",
             *schedule_comparison(directory,read),
             "## Full N-body programs", "",
             "The five-body row uses median process time over seven runs. Each CFAL row",
             "is one cold call per implementation with four workers each. The repeats",
             "use the rebuilt compiler and reverse the order of the three datasets.",
             "Auto rows compile [nbody.mec](../../nbody.mec) directly. The other CFAL",
             "rows use the earlier manual schedules. Every final position is checked",
             "against Futhark. Failed calls have no timing.", "",
             "| Case | Mech seconds | Futhark seconds | Mech | Futhark |",
             "|---|---:|---:|---:|---:|"]
    if (directory / "five.json").exists():
        t = read("five.json")["median_seconds"]
        lines.append(record("Benchmark Game, 5 × 50,000,000", "five.json", t["mech"], t["futhark"], 7))
    for name in ("array-1000", "array-10000", "array-100000",
                 "array-first-1000", "array-first-10000", "array-first-100000",
                 "dest-1000", "dest-10000", "dest-100000",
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
            if name.startswith("array-first-"):
                label += " (first build)"
            if name.startswith("repeat-"):
                label += " (repeat)"
            if row["status"] != "passed":
                lines.append(f"| [{label}]({file}) | — | — | — | failed validation |")
            else:
                lines.append(record(label, file, row["mean_seconds"],
                                    statistics.mean(data["futhark_multicore_samples_seconds"]),
                                    len(row["samples_seconds"])))
    if any((directory / file).exists() for file in ("array-attention.json", "array-attention-full.json",
                                                   "packed.json", "packed-full.json",
                                                   "optimized-compact.json", "grid-full.json")):
        lines += ["", "## Optimized single-worker CPU programs", "",
                  "All rows use FP32 for Attention and FP64 for MultiGrid and point coordinates.",
                  "Auto rows compile [attention-f32.mec](../../attention-f32.mec) directly.",
                  "Manual rows use the earlier separate tile and row kernels.",
                  "Full auto Attention rows with an archived reference reuse the matched M1 Futhark samples.",
                  "Each score divides mean Mech seconds by mean Futhark C seconds.",
                  "The small grid uses mgSAC. The full grids use the study’s mgNAS entry.",
                  "See [validation and timing details](README.md#optimized-single-worker-programs)."]
        for title, files in (("Full inputs", ("array-attention-full.json", "packed-full.json", "grid-full.json")),
                             ("Smaller controls", ("array-attention.json", "packed.json", "optimized-compact.json"))):
            if not any((directory / file).exists() for file in files):
                continue
            lines += ["", "### " + title, "",
                      "| Program and input | Mech seconds | Futhark seconds | Mech | Futhark |",
                      "|---|---:|---:|---:|---:|"]
            for file in files:
                if not (directory / file).exists():
                    continue
                data = read(file)
                for row in data["runs"]:
                    if row["status"] != "passed":
                        continue
                    if (data.get("threads",1) != 1 or row["futhark_source_sha256"] != PROGRAMS[row["kernel"]][1]
                            or len(row["samples_seconds"]) != len(row["futhark_c_samples_seconds"])
                            or len(row["samples_seconds"]) < 2):
                        raise ValueError("unmatched optimized samples")
                    paired = zip(row["samples_seconds"], row["futhark_c_samples_seconds"])
                    for actual, expected in paired:
                        relative_speed(actual, expected)
                    if row["kernel"] == "attention":
                        n, d = row["shape"]
                        schedule = "auto" if file.startswith("array-") else "manual"
                        label = f"Attention {n:,} × {d}, FP32, {schedule}"
                    elif row["kernel"] == "multigrid":
                        n, steps = row["case"].split("x")
                        label = f"MultiGrid {row.get('dataset','')} {n}³ × {steps}".replace("  ", " ")
                    else:
                        distribution, n = row["case"].split("-")
                        label = f"Quickhull {distribution}, {int(n):,} points"
                    lines.append(record(label, file, statistics.mean(row["samples_seconds"]),
                                        statistics.mean(row["futhark_c_samples_seconds"]),
                                        len(row["samples_seconds"])))
    lines += ["", "## Earlier CPU comparisons and N-body controls", "",
              "Each row compares mean warm times on the same input. The checked and compact",
              "paths use 15 samples. Source SIMD uses 25. Other SIMD controls use 35 unless marked.",
              "Single-worker rows use Futhark C.",
              "Four-worker rows use Futhark multicore. No local row contributes a GPU pair.", "",
              "| Program and input | Mech seconds | Futhark seconds | Mech | Futhark |",
              "|---|---:|---:|---:|---:|"]
    for file in ("array-control.json", "array-1k-3.json", "array-1k-3-repeat.json",
                 "destinations.json", "dest-1k-3.json", "symmetric.json", "fused.json",
                 "multi-1k-3.json", "compact.json", "local.json"):
        if not (directory / file).exists():
            continue
        data = read(file)
        for row in data["runs"]:
            if row["status"] != "passed" or row.get("threads", 1) != 1:
                continue
            if file in SHORT_MULTICORE:
                axis = data.get("schedule", "source")
                samples = row["samples_seconds"]
                times = data["futhark_multicore_samples_seconds"]
                if (axis != SHORT_MULTICORE[file] or data["workers"] != 4 or data["timing"] != "warm"
                        or (data["n"], data["steps"]) != (1000, 3) or row["cells"] != 3000
                        or data["futhark_sha256"] != PROGRAMS["nbody"][1]
                        or len(samples) != len(times) or len(samples) < 2
                        or (axis == "auto" and (row["profile"] != "strict"
                            or row["output_sha256"] != data["reference_output_sha256"]
                            or row["layout"]["workers"] != data["workers"]))):
                    raise ValueError(f"unmatched four-worker control in {file}")
                for actual, expected in zip(samples, times):
                    relative_speed(actual, expected)
                label = f"{axis.capitalize()} SIMD {row['profile']}, 4 workers, 1,000 × 3"
                if file == "array-1k-3-repeat.json":
                    label += f" ({len(samples)} calls)"
                ref = statistics.mean(times)
            else:
                ref = row["futhark_c_mean_seconds"]
                if file in ("array-control.json", "fused.json", "destinations.json", "symmetric.json"):
                    axis = data.get("schedule", "source").capitalize()
                    label = f"{axis} SIMD {row['profile']}, 1 worker, 1,000 × 3"
                else:
                    mode = "Checked" if file == "local.json" else "Compact"
                    label = f"{mode} {row['program']}, {row['case']}"
                    if row["kernel"] == "attention" and file == "compact.json":
                        label += " (FP64 control)"
            lines.append(record(label, file, statistics.mean(row["samples_seconds"]), ref, len(row["samples_seconds"])))
    lines += ["", "See [raw measurements from the study](published-relative.md)",
              "and [CPU/GPU portability against the optimized baselines](scorecard.md)."]
    (directory / "mech.md").write_text("\n".join(lines) + "\n")
    with (directory / "local-ratios.csv").open("w", newline="") as f:
        fields = ("case", "evidence", "samples", "mech_seconds", "futhark_seconds",
                  "mech_relative_to_mech", "futhark_relative_to_mech")
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(detail)


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    rows = datasets(appendix=True)
    published_raw(rows, directory)
    generate_m1(directory)
    if any((directory / f).exists() for f in (*SHORT_MULTICORE, "array-control.json", "array-attention.json",
                                              "array-attention-full.json", "array-1000.json",
                                              "five.json", "destinations.json", "packed.json",
                                              "optimized-compact.json", "grid-full.json", "packed-full.json")):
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
        "See [local N-body comparisons](nbody-m1.md) and [all local runs](mech.md)",
        "for comparisons with Mech set to 1.000×.", "",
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
