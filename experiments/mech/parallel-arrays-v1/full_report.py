"""Build the complete study and M1 tables without pooling different machines or inputs."""
import json
import math
from statistics import mean

import baseline_report as baseline
import nbody_report
import scan_report
from baseline_cpu import REVISION, checked_time
from m1_dace_attention import BLOCK, SOURCE as DACE_SOURCE
from paper_results import FULL, read_paper, write_csv
from portability import datasets
from run import ROOT, file_digest
from upstream import PROGRAMS

PRIOR = FULL.parent / "apple-m1-baselines"
ORDERED = scan_report.ARCHIVE
OTHER = FULL.parent / "apple-m1-qualification"
INPUTS = {r["dataset"]: r for r in datasets(True)}
HULL_OBJECT = "615dfdd2ce61343cbf6f92353629e4f5d51c2e87a5f06a9868b494c3a64eb368"


def load(path):
    return json.loads(path.read_text())


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def units(ds, seconds):
    """Use the study's nominal work counts, even if a compiler avoids work."""
    seconds = checked_time(seconds)
    n = int(ds["n"])
    if ds["unit"] == "s":
        return seconds
    if ds["workload"] == "nbody":
        work = (19 * n * n + 12 * n) * int(ds["steps"])
    elif ds["workload"] == "mg":
        work = 58 * n**3 * int(ds["steps"])
    else:
        work = n * n * (4 * int(ds["d"]) + 5)
    return work / (1e9 * seconds)


def matching(report, ref, workers, revision=True):
    require(report["cfal"] == REVISION and report["cpu"] == "Apple M1" and report["workers"] == workers
            and "AC Power" in report["power"] and report["power"] == ref["power"]
            and report["system"].removesuffix("-Mach-O") == ref["system"].removesuffix("-Mach-O")
            and (not revision or report["mech_revision"] == ref["mech_revision"]), "different host or build")


def comparison(name, data, mech, other, check, evidence, *, variant="optimized", fixed=None):
    ds = INPUTS[name]
    kernel = ds["workload"]
    require(len(mech) == len(other) > 0, "unpaired samples")
    mt, bt = (mean(map(checked_time, samples)) for samples in (mech, other))
    return dict(workload=kernel, dataset=name, n=ds["n"], steps=ds["steps"], d=ds["d"],
                workers=data["workers"], baseline=baseline.NATIVE[kernel], variant=variant,
                calls=len(mech), mech_seconds=mt, baseline_seconds=bt, unit=ds["unit"],
                mech_value=units(ds, mt), baseline_value=units(ds, bt),
                mech_relative_to_baseline=bt / mt, baseline_relative_to_mech=mt / bt,
                validation=check, earlier_baseline_seconds=fixed,
                mech_relative_to_earlier=checked_time(fixed) / mt if fixed else None,
                mech_revision=data["mech_revision"], evidence=evidence,
                mech_samples=mech, baseline_samples=other)


def nbody_rows(directory, body):
    serial = load(directory / "nbody-1c.json")
    strict = load(directory / "nbody-strict-1c.json")
    for data, variant in [(serial, "optimized"), (strict, "strict")]:
        matching(data, body, 1)
        require(data["ordered_reference_sha256"] == file_digest(ORDERED / "nbody.json")
                and data["executable_sha256"] == body["builds"][variant]["executable_sha256"],
                "different N-body reference")
    require(serial["mech_source_sha256"] == body["mech_source_sha256"]
            and serial["driver_sha256"] == body["driver_sha256"], "different Mech source or compiler")
    previous = load(PRIOR / "nbody.json")
    for row, old, run, ordered in zip(body["runs"], previous["runs"], serial["runs"], strict["runs"], strict=True):
        name = baseline.key("nbody", row)
        for obs in (run, ordered):
            require(all(obs[k] == row[k] for k in ("n", "steps", "input_sha256")), "different input")
        mech, fast = run["calls"]
        require([mech["program"], fast["program"]] == ["mech", "optimized"]
                and mech["output_sha256"] == row["mech_sha256"] == ordered["output_sha256"]
                and fast["output_sha256"] == row["optimized_sha256"], "different N-body result")
        for variant, call in [("optimized", fast), ("strict", ordered)]:
            check = baseline.verify("nbody", body, row, variant)
            yield comparison(name, serial, [mech["seconds"]], [call["seconds"]], check,
                             "nbody-1c.json" + (" nbody-strict-1c.json" if variant == "strict" else ""),
                             variant=variant)
            yield comparison(name, body, row["mech"], row[variant], check, "../apple-m1-ordered-scans/nbody.json",
                             variant=variant, fixed=mean(old[variant]))


def grid_attention_rows(directory, body):
    repeat = load(directory / "recheck.json")
    matching(repeat, body, 1)
    require(len(repeat["attention"]) == 4 and len(repeat["multigrid"]) == 24, "incomplete order check")
    for kernel in ("mg", "attention"):
        filename = baseline.FILES[kernel]
        data, prior = load(directory / filename), load(PRIOR / filename)
        matching(data, body, 1)
        matching(prior, body, 1, revision=False)
        for i, (row, old) in enumerate(zip(data["runs"], prior["runs"], strict=True)):
            name = baseline.key(kernel, row)
            check = baseline.verify(kernel, data, row, "optimized")
            baseline.verify(kernel, prior, old, "optimized")
            require(name == baseline.key(kernel, old) and row["input_sha256"] == old["input_sha256"]
                    and len(row["mech"]) == len(row["optimized"]) == 2, "changed control or sample count")
            m, b = list(row["mech"]), list(row["optimized"])
            if kernel == "mg":
                pairs = {"A": 4, "B": 6, "C": 2}[name]
                obs = [r for r in repeat["multigrid"] if r["dataset"] == name]
                require([r["order"] for r in obs] == [["current", "nas"], ["nas", "current"]] * pairs
                        and row["optimized_residual"] == old["optimized_residual"], "different grid or order")
                m.extend(r["seconds"]["current"] for r in obs)
                b.extend(r["seconds"]["nas"] for r in obs)
            else:
                obs = repeat["attention"][i]
                require(all(row[k] == obs[k] == old[k] for k in
                            ("n", "d", "input_sha256", "optimized_sha256", "output_sha256"))
                        and obs["order"] == ["mech", "optimized"] and obs["max_abs_error"] <= 2e-6
                        and len(obs["mech"]) == len(obs["optimized"]) == 2, "changed Attention result")
                m.extend(obs["mech"])
                b.extend(obs["optimized"])
            yield comparison(name, data, m, b, check, filename + " recheck.json", fixed=mean(old["optimized"]))


def hull_rows(body):
    hull = load(ORDERED / "quickhull.json")
    matching(hull, body, 1, revision=False)
    scan_report.hull_table(hull)
    require(hull["build"]["object_sha256"] == HULL_OBJECT, "changed Quickhull object")
    for ref in load(PRIOR / "hull-mech.json")["runs"]:
        times = {"mech": [], "pbbs": []}
        for row in hull["runs"]:
            if row["dataset"] == ref["dataset"]:
                for call in row["calls"]:
                    times[call["program"]].extend(call["seconds"])
        yield comparison(ref["dataset"], hull, times["mech"], times["pbbs"], "exact indices",
                         "../apple-m1-ordered-scans/quickhull.json", fixed=mean(ref["optimized"]))


def local_rows(directory=FULL):
    body = load(ORDERED / "nbody.json")
    matching(body, body, 4)
    scan_report.body_table(body)
    result = [*nbody_rows(directory, body), *grid_attention_rows(directory, body), *hull_rows(body)]
    expected = {(name, 1, "optimized") for name in INPUTS}
    expected.update((name, w, v) for name, ds in INPUTS.items() if ds["workload"] == "nbody"
                    for w in (1, 4) for v in ("strict", "optimized"))
    require(len(result) == len(expected) and
            {(r["dataset"], r["workers"], r["variant"]) for r in result} == expected, "incomplete local results")
    return result


def language_rows(local, directory=FULL):
    """The CFAL language version of N-body has its own masses, step and update."""
    rows = []
    for r in nbody_report.collect(OTHER):
        if r["workers"] != 4:  # exclude the 3-step GNU APL smoke test
            continue
        name = f"{r['n'] // 1000}k"
        rows.append(dict(dataset=name, profile="signed masses", workers=4, program=r["language"],
                         seconds=r["seconds"], calls=r["calls"], validation="passed",
                         relative_to_mech=r["relative_to_mech"],
                         evidence=" ".join("../apple-m1-qualification/" + f for f in r["evidence"].split())))
    require(len(rows) == 15, "incomplete signed-mass runs")

    fut = load(directory / "futhark.json")
    attention = load(OTHER / "array-attention-full.json")
    base = load(directory / "attention.json")
    matching(fut, base, 1)
    require(fut["backend"] == "c" and attention["threads"] == 1 and attention["full"]
            and attention["system"] == base["system"] and len(fut["runs"]) == 6,
            "unexpected Futhark host or parameters")
    refs = {}
    for kernel, data in [("attention", base), ("mg", load(directory / "grid-mech.json")),
                         ("quickhull", load(PRIOR / "hull-mech.json"))]:
        for r in data["runs"]:
            refs[baseline.key(kernel, r)] = r
    for record in local:
        if record["workload"] == "nbody":
            continue
        name, ref = record["dataset"], refs.pop(record["dataset"])
        rows.append(dict(dataset=name, profile="native inputs", workers=1, program="Mech",
                         seconds=record["mech_seconds"], calls=record["calls"], validation=record["validation"],
                         relative_to_mech=1., evidence=record["evidence"]))
        if record["workload"] == "attention":
            run, = [r for r in attention["runs"] if r["case"] == name]
            require(run["futhark_source_sha256"] == PROGRAMS["attention"][1] and run["status"] == "passed"
                    and run["max_abs_error"] == 0 and all(run[k] == ref[k] for k in ("input_sha256", "output_sha256")),
                    "different Futhark Attention reference")
            samples = run["futhark_c_samples_seconds"]
            evidence = "../apple-m1-qualification/array-attention-full.json"
            validation = "exact"
        else:
            run, = [r for r in fut["runs"] if r["dataset"] == name]
            kind = "multigrid" if record["workload"] == "mg" else "quickhull"
            require(run["source_sha256"] == PROGRAMS[kind][1] and run["kernel"] == kind
                    and all(run[k] == ref[k] for k in ("input_sha256", "n")), "different Futhark input or program")
            evidence = "futhark.json"
            samples = [] if "error" in run else [run["seconds"]]
            if not samples:
                validation = run["error"]
            elif kind == "multigrid":
                require(run["steps"] == ref["steps"] and run["warmups"] == 0 and
                        run["matched"] == math.isclose(run["residual"], ref["optimized_residual"], rel_tol=1e-8),
                        "inconsistent residual check")
                validation = "residual" if run["matched"] else "timing only"
            else:
                require(run["pbbs_sha256"] == ref["optimized_sha256"] and run["warmups"] == 1 and
                        run["pbbs_count"] == ref["optimized_count"] and
                        run["matched"] == (run["output_sha256"] == run["expected_sha256"] and
                                           run["count"] == run["pbbs_count"]), "inconsistent vertex check")
                validation = "exact coordinates" if run["matched"] else "timing only"
        seconds = mean(map(checked_time, samples)) if samples else None
        score = record["mech_seconds"] / seconds if seconds and validation != "timing only" else None
        rows.append(dict(dataset=name, profile="native inputs", workers=1, program="Futhark", seconds=seconds,
                         calls=len(samples), validation=validation, relative_to_mech=score, evidence=evidence))
    require(not refs, "missing local input")
    dace = load(directory / "dace-attention.json")
    matching(dace, base, 1)
    require(dace["block"] == BLOCK and dace["source_sha256"] == DACE_SOURCE
            and [(r["n"], r["d"]) for r in dace["controls"]] == [(256, 64), (256, 128)]
            and all(0 <= r["max_abs_error"] <= 2e-6 for r in dace["controls"] + dace["runs"]),
            "invalid DaCe Attention kernel or controls")
    for run, ref in zip(dace["runs"], base["runs"], strict=True):
        name = baseline.key("attention", ref)
        require(len(run["seconds"]) == 2 and checked_time(run["warmup"]) > 0 and
                all(run[k] == ref[k] for k in ("n", "d", "input_sha256", "output_sha256")),
                "different DaCe Attention shape, input or output")
        mt, = [r["mech_seconds"] for r in local if r["dataset"] == name]
        elapsed = mean(map(checked_time, run["seconds"]))
        rows.append(dict(dataset=name, profile="native inputs", workers=1, program="DaCe", seconds=elapsed,
                         calls=2, validation="exact", relative_to_mech=mt / elapsed, evidence="dace-attention.json"))
    return rows



def markdown(local, paper, languages):
    """Keep the full chart readable in a repository viewer without JavaScript."""
    names = {**baseline.NAMES, "attention": "Attention"}
    labels = {"1c": "EPYC, 1 core", "cpu": "EPYC, 32 cores", "gpu": "A30 GPU"}

    def title(r):
        name = r["dataset"]
        if r["workload"] == "attention":
            name = f"{int(r['n']):,} × {r['d']}"
        return names[r["workload"]] + " " + name

    lines = [
        "# Parallel array benchmark",
        "",
        "[Interactive chart](index.html) · [Methods](README.md) · [Apple M1 data](local.csv) · "
        "[Full paper data](paper.csv) · [Other M1 programs](languages.csv)",
        "",
        "## Mech on Apple M1",
        "",
        "**Above 1× means Mech was faster.** Divide the native mean in seconds by the Mech mean. "
        "The earlier column holds the previous native mean fixed. A dash means there is no matching control. "
        "Timing-only rows fail the output check and do not count as wins.",
    ]
    for workers, variant, caption in ((1, "optimized", "One worker"), (4, "optimized", "Four workers"),
                                      (1, "strict", "Strict C, one worker"), (4, "strict", "Strict C, four workers")):
        rows = [r for r in local if r["workers"] == workers and r["variant"] == variant]
        lines += ["", "### " + caption, "",
                  "| Input | Native program | Mech s | Native s | Mech speedup | Earlier | Calls each | Output |",
                  "|---|---|---:|---:|---:|---:|---:|---|"]
        for r in rows:
            old = r["mech_relative_to_earlier"]
            earlier = "—" if old is None else f"{old:.3f}×"
            speed = f"{r['mech_relative_to_baseline']:.3f}×"
            if r["validation"] != "timing only" and r["mech_relative_to_baseline"] > 1:
                speed = f"**{speed}**"
            lines.append(f"| {title(r)} | {r['baseline']} | {r['mech_seconds']:.4f} | "
                         f"{r['baseline_seconds']:.4f} | {speed} | {earlier} | {r['calls']} | {r['validation']} |")
    lines += ["", "## Full published results", "",
              "These are the [Appendix A means](https://doi.org/10.1016/j.jpdc.2026.105375). "
              "Higher GFLOP/s and lower seconds are better. Bold language means match or exceed the "
              "baseline on the same target. A dash means no result was reported. Quickhull has no GPU "
              "baseline. Neither study machine has Mech measurements."]
    for target, label in labels.items():
        lines += ["", "### " + label, "",
                  "| Input | Unit | Baseline | Accelerate | APL | DaCe | Futhark | SaC |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"]
        for ds in INPUTS.values():
            cells = [title(ds), ds["unit"]]
            for r in paper:
                if r["dataset"] == ds["dataset"] and r["target"] == target:
                    value = r["mean"] or "—"
                    if r["program"] != "baseline" and float(r["relative_to_baseline"] or 0) >= 1:
                        value = f"**{value}**"
                    cells.append(value)
            lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "## Other Apple M1 programs", "",
              "These times are in seconds. The four-worker signed-mass runs use the "
              "[earlier M1 language tests](../apple-m1-qualification/nbody-m1.md). "
              "They use different initial conditions and integration rules from the OpenMP C rows above."]
    for workers in [4, 1]:
        table = [r for r in languages if r["workers"] == workers]
        programs = list(dict.fromkeys(r["program"] for r in table))
        lines += ["", "### " + ("Four workers, signed masses" if workers == 4 else "One worker, native inputs"),
                  "", "| Input | " + " | ".join(programs) + " |", "|---|" + "---:|" * len(programs)]
        for name in dict.fromkeys(r["dataset"] for r in table):
            cells = [title(INPUTS[name])]
            for program in programs:
                matches = [r for r in table if r["dataset"] == name and r["program"] == program]
                if matches and matches[0]["seconds"]:
                    r, = matches
                    cells.append(f"{r['seconds']:.4f}" + ("†" if r["validation"] == "timing only" else ""))
                else:
                    cells.append("—")
            lines.append("| " + " | ".join(cells) + " |")
    if any(r["validation"] == "timing only" for r in languages):
        lines += ["", "† Timing only. The final output differs from the control."]
    return "\n".join(lines) + "\n"


def report(directory=FULL):
    paper = read_paper(directory / "paper.csv")
    local = local_rows(directory)
    languages = language_rows(local, directory)
    write_csv(directory / "local.csv", [{k: v for k, v in r.items() if not k.endswith("_samples")} for r in local])
    write_csv(directory / "languages.csv", languages)
    (directory / "comparison.md").write_text(markdown(local, paper, languages))
    data = dict(paper=paper, local=local, languages=languages)
    page = (ROOT / "full_report.html").read_text()
    require(page.count("{{BENCHMARK_DATA}}") == 1, "unexpected template")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    (directory / "index.html").write_text(page.replace("{{BENCHMARK_DATA}}", payload))


if __name__ == "__main__":
    report()
