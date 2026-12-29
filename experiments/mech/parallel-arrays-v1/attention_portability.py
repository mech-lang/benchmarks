"""Reconcile all three target comparisons. Times never cross target boundaries."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import covariance, fmean, geometric_mean, median, variance

from attention_controls import RECTANGLES, renamed_source
from attention_teams import BATCH, GPU, LIMIT, MODES, SAMPLES, precise, stats
from m1_gpu import ARCHIVE, SOURCE, STUDY, TOLERANCE, summary
from run import ROOT, digest, file_digest

RESULTS = ROOT / "results/apple-m1-attention"
DRAFT16 = ROOT / "results/apple-m1-attention-draft16"
TARGETS = ("CPU 1", "CPU 4", "GPU")
# Two-sided 95% Student critical values by degrees of freedom for paired
# CPU launches, GPU submissions and solves in the validation report.
CRITICAL = {3: 3.182446, 5: 2.570582, 7: 2.364624, 9: 2.262157, 11: 2.200985,
            13: 2.160369, 15: 2.131450, 17: 2.109816, 19: 2.093024, 21: 2.079614,
            23: 2.068658, 29: 2.045230}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def paired_interval(mech, native):
    """Invert the paired t test of native - ratio * mech (Fieller interval)."""
    count = len(mech)
    require(len(native) == count and count-1 in CRITICAL, "unexpected pair count")
    x, y = fmean(mech), fmean(native)
    scale = CRITICAL[count-1]**2 / count
    a = x*x - scale*variance(mech)
    b = x*y - scale*covariance(mech, native)
    c = y*y - scale*variance(native)
    require(a > 0, "unbounded interval")
    root = math.sqrt(max(0, b*b - a*c))
    return (b-root)/a, (b+root)/a


def compare(pairs):
    by_program = {k: [t for p in pairs for t in p[k]] for k in ("native", "mech")}
    n, m = by_program["native"], by_program["mech"]
    first = [p["order"][0] for p in pairs]
    require(first.count("mech") == first.count("native") == len(pairs)//2, "unbalanced launches")
    # The three calls in each CPU process share a warmup. Group them before
    # estimating the spread to avoid treating them as independent processes.
    a, b = ([fmean(p[key]) for p in pairs] for key in ("mech", "native"))
    low, high = paired_interval(a, b)
    ratios = {}
    for key in ("mech", "native"):
        means = [fmean(t for t, order in zip(xs, first) if order == key) for xs in (a, b)]
        ratios[key + "_first"] = means[1] / means[0]
    return dict(calls=len(m), native=fmean(n)/fmean(m), median=median(n)/median(m),
                lower=low, upper=high, **ratios, mech_ms=fmean(m)*1000, native_ms=fmean(n)*1000)


def cpu_pairs(record, prior, offset):
    pairs = record["pairs"]
    require(BATCH <= len(pairs) <= LIMIT and len(pairs) % BATCH == 0, "incomplete CPU series")
    for i, pair in enumerate(pairs):
        order = ["native", "mech"] if (i+offset) % 2 else ["mech", "native"]
        require(pair["order"] == order, "unexpected CPU launch order")
        for key in order:
            summary(pair[key], SAMPLES)
    for count in range(BATCH, len(pairs), BATCH):
        require(not precise(stats(pairs[:count])), "continued after meeting the precision target")
    means = stats(pairs)
    ratio = means["native"]["mean_seconds"] / means["mech"]["mean_seconds"]
    require(record["stats"] == means and ratio == record["native_relative_time"]
            and record["precision_met"] and precise(means), "invalid or imprecise CPU series")
    require(record["input_sha256"] == prior["input_sha256"] and record["output_sha256"] == dict(
        mech=prior["output_sha256"]["current"], native=prior["output_sha256"]["neon"]),
        "changed CPU inputs or outputs")
    require(0 <= record["max_abs_error"] == prior["max_abs_error"] <= TOLERANCE,
            "CPU output error")
    return pairs


def gpu_pairs(row, prior, samples):
    runner = row["runner"]
    require(row["status"] == "passed" and row["precision_met"]
            and runner["device"] == "Apple M1" and runner["warmups"] == 4
            and runner["order"] == "alternating, Mech first" and samples == 30, "unexpected GPU run")
    require(row["input_sha256"] == prior["input_sha256"]
            and row["output_sha256"]["cpu"] == prior["output_sha256"]["current"],
            "changed GPU input or CPU oracle")
    errors = row["max_abs_error"]
    require(set(errors) == {"cpu_mech", "mech_native", "cpu_native"}
            and all(0 <= e <= TOLERANCE for e in errors.values()), "GPU output error")
    for prefix, data in (("", runner), ("gpu_", runner["gpu_seconds"])):
        means = {k: summary(data[k], samples) for k in ("mech", "native")}
        ratio = means["native"]["mean_seconds"] / means["mech"]["mean_seconds"]
        require(row[prefix + "stats"] == means and precise(means)
                and row["relative_" + prefix + "time"] == dict(native=ratio, mech=1.0),
                "invalid GPU statistics")
    return [dict(mech=[a], native=[b], order=["native", "mech"] if i % 2 else ["mech", "native"])
            for i, (a, b) in enumerate(zip(runner["mech"], runner["native"], strict=True))]


def load(folder, gpu):
    reports = [json.loads((folder / f"cpu-{part}.json").read_text()) for part in (1, 4, "4-repeat")]
    files = {mode: gpu / f"attention-full-{mode}.json" for mode in MODES}
    metal = {mode: json.loads(path.read_text()) for mode, path in files.items()}
    archive = json.loads(ARCHIVE.read_text())
    study = json.loads(STUDY.read_text())
    sha = file_digest(SOURCE)
    one = reports[0]
    require(sha == study["mech_source_sha256"], "unexpected Mech source")
    for doc in [*reports, *metal.values()]:
        require(doc["source_sha256"] == sha and doc["driver_sha256"] == one["driver_sha256"]
                and doc["system"] == one["system"] and doc["power"] == one["power"]
                and len(doc["runs"]) == 4, "unmatched source, build, system or cases")
    for team, doc in zip((1, 4, 4), reports, strict=True):
        require(doc.get("finished_utc") and team == doc["workers"] and doc["calls_per_launch"] == SAMPLES
                and doc["native"] == one["native"] and doc["mech_revision"] == one["mech_revision"]
                and doc["gpu_sha256"] == {k: file_digest(path) for k, path in files.items()}
                and doc["archive_sha256"] == file_digest(ARCHIVE), "mismatched CPU control")
        for key in ("cpu", "cfal", "gcc"):
            require(doc[key] == study[key], f"changed CPU setup: {key}")
    for key in ("flags", "block", "mixed_controls", "main_sha256", "matmul_sha256", "neon_sha256"):
        require(one["native"][key] == study[key], f"changed native control: {key}")
    for mode, doc in metal.items():
        require(doc["inputs"] == mode and doc["max_abs_tolerance"] == TOLERANCE
                and doc["cpu_archive_sha256"] == one["archive_sha256"], "changed GPU inputs or reference")
    require(len({doc["runner_sha256"] for doc in metal.values()}) == 1, "changed GPU runner")
    return reports, metal, archive


def scores(folder=RESULTS, gpu=GPU):
    reports, metal, archive = load(folder, gpu)
    results = []
    for i, ref in enumerate(archive["runs"]):
        rows = [doc["runs"][i] for doc in reports]
        dims = [ref["n"], ref["d"]]
        for doc, row in zip(reports, rows, strict=True):
            layout = row["layout"]
            require([row["n"], row["d"]] == dims == layout["output_shape"]
                    and layout["workers"] == doc["workers"] and layout["schedule"] == "row-products"
                    and row["host_sha256"] == ref["builds"]["current"]["host_sha256"],
                    "wrong shape, schedule or host")
        require(rows[1]["objects"] == rows[2]["objects"] and rows[1]["layout"] == rows[2]["layout"],
                "four-worker build changed")
        common = [{k: v for k, v in row["objects"].items() if k != "array"} for row in rows]
        require(common[0] == common[1] == common[2], "changed CPU products or transform")
        for j, mode in enumerate(MODES):
            prior = ref[mode]
            gpu_row = metal[mode]["runs"][i]
            require([gpu_row["n"], gpu_row["d"]] == dims
                    and gpu_row["cpu_objects"] == rows[0]["objects"]
                    and all(row["metal"] == {k: gpu_row[k] for k in ("plan_sha256", "shader_sha256")}
                            for row in rows), "different CPU objects or Metal program")
            groups = [cpu_pairs(row[mode], prior, i+j+(k == 2)) for k, row in enumerate(rows)]
            gpu_group = gpu_pairs(gpu_row, prior, metal[mode]["samples"])
            for target, group in zip(TARGETS, (groups[0], groups[1]+groups[2], gpu_group), strict=True):
                results.append(dict(n=dims[0], d=dims[1], inputs=mode, target=target,
                                    mech=1., **compare(group)))
    return results


def audit(folder):
    controls = json.loads((folder / "controls.json").read_text())
    doc = json.loads((folder / "cpu-1.json").read_text())
    require(controls["source_sha256"] == file_digest(SOURCE)
            and controls["driver_sha256"] == doc["driver_sha256"]
            and controls["matched_shapes"] == [[r["n"], r["d"]] for r in doc["runs"]],
            "missing renamed controls")
    for case, (dims, alternate, kind) in zip(controls["rectangular"], RECTANGLES, strict=True):
        require(case["source_sha256"] == digest(renamed_source(alternate).encode())
                and case["dimensions"] == list(dims) and case["schedule"] == kind
                and 0 <= case["max_error_gpu"] <= TOLERANCE and 0 <= case["max_error_cpu"] <= TOLERANCE,
                "failed rectangular controls")


def extensions(folder):
    """List every precision extension with all earlier samples retained."""
    lines = ["| Workers | Series | Shape | Inputs | Calls | Native / Mech | Larger relative SE |",
             "|---:|---|---|---|---:|---:|---:|"]
    for suffix, series in (("1", "First"), ("4", "First"), ("4-repeat", "Repeat")):
        doc = json.loads((folder / f"cpu-{suffix}.json").read_text())
        for row in doc["runs"]:
            for mode in MODES:
                pairs = row[mode]["pairs"]
                if len(pairs) == BATCH:
                    continue
                for count in range(BATCH, len(pairs)+1, BATCH):
                    means = stats(pairs[:count])
                    ratio = means["native"]["mean_seconds"] / means["mech"]["mean_seconds"]
                    spread = max(m["relative_se"] for m in means.values())
                    lines.append(f'| {doc["workers"]} | {series} | {row["n"]:,} × {row["d"]} | '
                                 f'{mode} | {count * SAMPLES} | {ratio:.3f}× | {spread:.2%} |')
    return "\n".join(lines) if len(lines) > 2 else "No series needed additional calls."


def bounds_table(folder):
    """Compare the two checked GPU builds on identical inputs and outputs."""
    archive = json.loads(ARCHIVE.read_text())
    output = ["| Shape | Inputs | MPSGraph / per-operation | MPSGraph / bounded | Per-operation / bounded |",
              "|---|---|---:|---:|---:|"]
    builds = [set(), set()]
    for mode in MODES:
        name = f"attention-full-{mode}.json"
        docs = [json.loads((d / name).read_text()) for d in (folder / "per-operation", folder)]
        for binaries, doc in zip(builds, docs, strict=True):
            require(doc["inputs"] == mode and doc["source_sha256"] == file_digest(SOURCE)
                    and doc["cpu_archive_sha256"] == file_digest(ARCHIVE)
                    and doc["max_abs_tolerance"] == TOLERANCE and doc["power"] == docs[0]["power"]
                    and doc["system"] == docs[0]["system"], "unmatched GPU control")
            binaries.add((doc["driver_sha256"], doc["runner_sha256"]))
        for prior, old, new in zip(archive["runs"], *(d["runs"] for d in docs), strict=True):
            n, d = prior["n"], prior["d"]
            for row, doc in zip((old, new), docs, strict=True):
                require((row["n"], row["d"]) == (n, d), "different GPU dimensions")
                gpu_pairs(row, prior[mode], doc["samples"])
            require(old["output_sha256"] == new["output_sha256"], "GPU output bits changed")
            # The only dispatch change must be the input scan and its two
            # alternative kernels. Both plans have the same logical graph.
            expected = json.loads(json.dumps(new["plan"]))
            kernel, = expected["schedule"]["kernels"]
            groups = kernel.pop("bounds_groups", None)
            require(groups == (2*n*d + 511)//512 and old["plan"] == expected
                    and old["shader_sha256"] != new["shader_sha256"], "changed GPU graph or missing bounds scan")
            change = old["stats"]["mech"]["mean_seconds"] / new["stats"]["mech"]["mean_seconds"]
            output.append(f'| {n:,} × {d} | {mode} | {old["relative_time"]["native"]:.3f}× | '
                          f'{new["relative_time"]["native"]:.3f}× | {change:.3f}× |')
    require(all(len(xs) == 1 for xs in builds) and builds[0] != builds[1], "unexpected GPU builds")
    return "\n".join(output)


def table(records, mode):
    rows = [r for r in records if r["inputs"] == mode]
    output = ["| Shape | Mech | Native CPU, 1 worker | Native CPU, 4 workers | Native GPU |",
              "|---|---:|---:|---:|---:|"]
    for a, b, c in zip(rows[::3], rows[1::3], rows[2::3], strict=True):
        output.append(f'| {a["n"]:,} × {a["d"]} | 1.000× | ' +
                      " | ".join(f'{r["native"]:.3f}×' for r in (a, b, c)) + " |")
    output.append("| Geometric mean | 1.000× | " + " | ".join(
        f"{geometric_mean(r['native'] for r in rows if r['target'] == t):.3f}×" for t in TARGETS) + " |")
    return "\n".join(output)


def elapsed(records):
    output = ["| Shape | Inputs | 1 CPU worker | 4 CPU workers | GPU |",
              "|---|---|---:|---:|---:|"]
    for mode in MODES:
        rows = [r for r in records if r["inputs"] == mode]
        for a, b, c in zip(rows[::3], rows[1::3], rows[2::3], strict=True):
            output.append(f'| {a["n"]:,} × {a["d"]} | {mode} | ' +
                          " | ".join(f'{r["mech_ms"]:,.2f} / {r["native_ms"]:,.2f}'
                                     for r in (a, b, c)) + " |")
    return "\n".join(output)


def multicore(records, folder=RESULTS):
    series = [json.loads((folder / name).read_text())["runs"]
              for name in ("cpu-4.json", "cpu-4-repeat.json")]
    output = ["| Shape | Inputs | Native, first series | Native, repeat | Pooled 95% interval |",
              "|---|---|---:|---:|---:|"]
    pooled = [r for r in records if r["target"] == "CPU 4"]
    for row in pooled:
        n, d, mode = row["n"], row["d"], row["inputs"]
        ratios = [next(item[mode]["native_relative_time"] for item in group
                       if (item["n"], item["d"]) == (n, d)) for group in series]
        output.append(f'| {n:,} × {d} | {mode} | {ratios[0]:.3f}× | {ratios[1]:.3f}× | '
                      f'{row["lower"]:.3f}–{row["upper"]:.3f}× |')
    return "\n".join(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", default=RESULTS, type=Path)
    parser.add_argument("--gpu", default=GPU, type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--bounds", action="store_true", help="include the checked GPU ablation")
    args = parser.parse_args()
    rows = scores(args.work, args.gpu)
    audit(args.work)
    for mode in MODES:
        print(mode, table(rows, mode), sep="\n")
    print(multicore(rows, args.work))
    print("Mean ms per call, Mech / native", elapsed(rows), sep="\n")
    print(extensions(args.work))
    if args.bounds:
        print(bounds_table(args.gpu))
    if args.csv:
        with args.csv.open("w", newline="") as out:
            writer = csv.DictWriter(out, rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
