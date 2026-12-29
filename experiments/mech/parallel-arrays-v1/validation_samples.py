"""Read full solves and trajectories. Reconcile with the individual M1 reports."""
from dataclasses import dataclass
import json
import math
from statistics import fmean

import attention_portability as attention
from baseline_cpu import checked_time
from draft16_suite import archive, check
import full_report
import grid_portability_report as grid
from grid_repeat import PAIR, verify_repeat
import hull_fusion_report
import nbody_portability_report as body
from run import ROOT, file_digest
import validation_hull

RESULTS = ROOT/"results"
STUDY = RESULTS/"apple-m1-validation"
SOURCES = {"nbody": "nbody-openmp.mec", "mg": "multigrid-typed.mec",
           "attention": "attention-f32.mec", "quickhull": "quickhull-recursive-filters.mec"}


@dataclass
class Measurement:
    baseline: str
    mech: list
    native: list
    revision: str
    calls_per_observation: int = 1
    device_times: tuple | None = None

    def __post_init__(self):
        if not self.mech or len(self.mech) != len(self.native):
            raise ValueError("unpaired measurements")
        if self.calls_per_observation < 1 or len(self.mech) % self.calls_per_observation:
            raise ValueError("incomplete measurement group")
        for t in self.mech + self.native:
            checked_time(t)
        if self.device_times is not None:
            for wall, device in zip((self.mech, self.native), self.device_times, strict=True):
                for elapsed, gpu in zip(wall, device, strict=True):
                    if checked_time(gpu) > elapsed:
                        raise ValueError("device time exceeds elapsed time")

    def observations(self):
        # CPU calls sharing a warmup are one paired process observation.
        size = self.calls_per_observation
        return tuple([fmean(series[i:i+size]) for i in range(0, len(series), size)]
                     for series in (self.mech, self.native))

    @property
    def ratio(self):
        return fmean(self.native)/fmean(self.mech)

    def reconcile(self, ratio):
        if not math.isclose(self.ratio, ratio, rel_tol=1e-12):
            raise ValueError("ratio disagrees with the workload report")
        return self


def launches(report, row, baseline, mech, native):
    def read(side, field="seconds"):
        return [c[field] for c in row["launches"] if c["side"] == side]
    device = tuple(read(s, "gpu_seconds") for s in (mech, native)) if report["kernel"] == "gpu" else None
    revision = report["mech_revision"]
    if "repeat_revision" in report and report["repeat_revision"] != revision:
        revision += "+" + report["repeat_revision"]
    return Measurement(baseline, read(mech), read(native), revision, device_times=device)


def nbody(supplement=None):
    cpu, gpu, receipt = body.load(RESULTS/"apple-m1-nbody-portability")
    ratios = body.validate(cpu, gpu, receipt)
    if supplement is not None:
        cpu, gpu = body.extended(supplement, cpu, gpu)
    serial = archive("apple-m1-full-draft16/nbody")
    check(serial["workers"], 1, "serial N-body")
    for i, (n, _, one, four, metal, _) in enumerate(ratios):
        name = f"{n//1000}k"
        r = serial["runs"][i]
        yield (name, "1c"), Measurement("Strict C", r["mech"], r["native"],
                                       serial["mech_revision"]).reconcile(one)
        for target, report, row, baseline, ratio in (
                ("cpu", cpu, cpu["runs"][i], "Strict C", four),
                ("gpu", gpu[i], gpu[i]["runs"][0], "Metal", metal)):
            item = launches(report, row, baseline, "mech", "native")
            if supplement is None:
                item.reconcile(ratio)
            yield (name, target), item


def extend_grid(data, group, folder, reference):
    extra = json.loads((folder/f"extra-{group}.json").read_text())
    grid.verify_group(group, extra, data["build"], reference, supplement=True)
    if extra["started_utc"] <= data[group]["started_utc"]:
        raise ValueError("expected a later measurement series")
    for original, additional in zip(data[group]["runs"], extra["runs"], strict=True):
        original["launches"].extend(additional["launches"])
        check(len(original["launches"]), 20, "ten calls on each side")


def grid_samples(folder, supplement=None):
    data = grid.load(folder)
    ratios = grid.summarize(data)
    single, controls, repeat = [archive("apple-m1-grid-layout/"+key)
                                for key in ("multigrid", "grid-controls", "order-repeat")]
    verify_repeat(single, controls, repeat)
    if supplement is not None:
        new = json.loads((supplement/"extra-serial.json").read_text())
        last = repeat[-1]
        check((last["dataset"], last["pairs"], len(new)), ("C", 3, 2*len(PAIR)), "serial extension")
        last["samples"].extend(new)
        last["pairs"] += 2
        verify_repeat(single, controls, repeat)
        for group in ("cpu", "gpu"):
            extend_grid(data, group, supplement, single)
    for i, r in enumerate(ratios):
        name = r["dataset"]
        m, b = [[c["seconds"] for c in repeat[i]["samples"] if c["worker"] == key]
                for key in ("current", "nas")]
        serial = Measurement("NAS", m, b, single["mech_revision"])
        if supplement is None:
            serial.reconcile(r["nas_over_mech_one_archived"])
        else:
            check(len(m), 10, "one-worker calls")
        yield (name, "1c"), serial
        for target, baseline, mech, native, key in [
                ("cpu", "NAS", "team", "nas", "nas_over_mech_four"),
                ("gpu", "Metal", "metal", "hand", "hand_over_mech_metal")]:
            report = data[target]
            item = launches(report, report["runs"][i], baseline, mech, native)
            if supplement is None:
                item.reconcile(r[key])
            yield (name, target), item


def verify_bridge_change(before, after):
    """Isolate the Metal bridge from changes to the compiler, program or control."""
    for field in ("source_sha256", "worker_source_sha256", "arithmetic_sha256", "control_sha256",
                  "control_host_sha256", "driver_sha256"):
        check(after[field], before[field], field)
    for side in grid.TARGETS:
        field = "shader_sha256" if side == "hand" else "object_sha256"
        check(after["builds"][side][field], before["builds"][side][field], side+" "+field)
    check(after["builds"]["hand"]["worker_sha256"], before["builds"]["hand"]["worker_sha256"],
          "handwritten Metal executable")
    if after["bridge_sha256"] == before["bridge_sha256"]:
        raise ValueError("unchanged Metal bridge")


def retained_grid(folder, previous):
    reference = archive("apple-m1-grid-layout/multigrid")
    data = {key: json.loads((folder/(key+".json")).read_text()) for key in ("build", "controls", "gpu")}
    grid.verify_build(data["build"], reference)
    grid.verify_controls(data["controls"])
    verify_bridge_change(previous["build"], data["build"])
    check(data["controls"], previous["controls"], "identical grid controls")
    grid.verify_group("gpu", data["gpu"], data["build"], reference)
    extend_grid(data, "gpu", folder, reference)
    for row, old in zip(data["gpu"]["runs"], previous["gpu"]["runs"], strict=True):
        reference_call = next(c for c in old["launches"] if c["side"] == "metal")
        for call in row["launches"]:
            if call["side"] == "metal":
                for key in ("peak_bytes", "dispatches", "result"):
                    check(call[key], reference_call[key], "retained Metal "+key)
        yield (row["dataset"], "gpu"), launches(data["gpu"], row, "Metal", "metal", "hand")


def attention_samples():
    folder = attention.DRAFT16
    attention.audit(folder)
    reports, metal, _ = attention.load(folder, folder)
    ratios = {(s["n"], s["d"], s["inputs"], s["target"]): s["native"]
              for s in attention.scores(folder, folder)}
    result = {"uniform": {}, "mixed": {}}
    for i, r in enumerate(reports[0]["runs"]):
        n, d = r["n"], r["d"]
        for mode, samples in result.items():
            for key, label, series in [("1c", "CPU 1", reports[:1]), ("cpu", "CPU 4", reports[1:]),
                                       ("gpu", "GPU", [metal[mode]])]:
                if key == "gpu":
                    record = series[0]["runs"][i]["runner"]
                    m, b = record["mech"], record["native"]
                    device = record["gpu_seconds"]["mech"], record["gpu_seconds"]["native"]
                    item = Measurement("MPSGraph", m, b, reports[0]["mech_revision"], device_times=device)
                else:
                    pairs = [p for doc in series for p in doc["runs"][i][mode]["pairs"]]
                    m, b = [[t for p in pairs for t in p[side]] for side in ("mech", "native")]
                    item = Measurement("NEON C", m, b, reports[0]["mech_revision"], attention.SAMPLES)
                samples[f"{n}-{d}", key] = item.reconcile(ratios[n, d, mode, label])
    return result


def quickhull(path):
    hull_fusion_report.validate(archive("apple-m1-hull-fusion/paired"))
    data = json.loads(path.read_text())
    check(data["build"]["source_sha256"], file_digest(ROOT/SOURCES["quickhull"]), "short source")
    for key, (m, b) in validation_hull.verify(data).items():
        yield (key, "1c"), Measurement("PBBS", m, b, data["mech_revision"], validation_hull.SAMPLES)


def sensitivity(samples, grid_path, pooled):
    # The initial launches are part of the pooled means. Show how the
    # conclusions change using only the new runs or either launch order.
    first = {f"{n//1000}k": i % 2 for i, n in enumerate(body.STUDY)}
    for (name, target), original in nbody():
        if target == "1c":
            continue
        item = pooled[name, target]
        offset = first[name]
        for variant, subset in (("original sample count", slice(0, len(original.mech))),
                                ("new pairs only", slice(len(original.mech), None)),
                                ("Mech first", slice(offset, None, 2)),
                                ("baseline first", slice(1-offset, None, 2))):
            yield dict(workload="nbody", dataset=name, target=target, variant=variant,
                       ratio=fmean(item.native[subset])/fmean(item.mech[subset]),
                       validation="exact positions")
    # Keep the earlier fast-math controls paired with the Mech launches from
    # their own study. Two final trajectories disagree with the strict result.
    rows = full_report.nbody_rows(full_report.FULL, archive("apple-m1-ordered-scans/nbody"))
    for row in rows:
        if row["variant"] == "optimized":
            yield dict(workload="nbody", dataset=row["dataset"],
                       target="1c" if row["workers"] == 1 else "cpu", variant="earlier fast C",
                       ratio=row["mech_relative_to_baseline"], validation=row["validation"])
    for (name, target), item in grid_samples(grid_path):
        if target != "1c" or name == "C":
            yield dict(workload="mg", dataset=name, target=target, variant="original sample count",
                       ratio=item.ratio, validation="exact RMS")
    initial = dict(grid_samples(grid_path/"initial"))
    for (name, target), item in initial.items():
        if target == "gpu":
            yield dict(workload="mg", dataset=name, target=target, variant="initial allocator",
                       ratio=item.ratio, validation="exact RMS")
    for (name, target), item in samples["mixed"].items():
        yield dict(workload="attention", dataset=name, target=target, variant="mixed input",
                   ratio=item.ratio, validation="within tolerance")


def load(folder=STUDY):
    both = attention_samples()
    grid_path = RESULTS/"apple-m1-grid-portability"
    main = {**dict(nbody(folder/"nbody")), **dict(grid_samples(grid_path, folder)),
            **both["uniform"], **dict(quickhull(folder/"quickhull.json"))}
    # Only replace the three GPU comparisons. Each series keeps its own
    # contemporaneous handwritten control, including the pre-change runs.
    updated = dict(retained_grid(folder/"metal", grid.load(grid_path)))
    prior = {key: main[key] for key in updated}
    main.update(updated)
    return main, list(sensitivity(both, grid_path, main)), prior
