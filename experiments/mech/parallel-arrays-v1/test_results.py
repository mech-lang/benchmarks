"""Check the archived evidence. No toolchain, timing threshold or GPU required."""
import csv
import json
import shutil
import statistics
import tempfile
import unittest
from pathlib import Path

from nbody_report import STUDY, collect, same_problem
from packed import archived_times, resume_full
from optimized import commands
from portability import datasets
from run import ROOT, digest, file_digest
from scorecard import generate, trial_samples
from upstream import PROGRAMS

RUN = ROOT / "results/apple-m1-qualification"
LEGACY = RUN / "legacy-kernels"


def read(name):
    return json.loads((RUN / (name + ".json")).read_text())


class ResultTests(unittest.TestCase):
    def test_probe_grid_and_cpu_controls(self):
        q = read("qualification")
        expected = [(row["workload"], row["dataset"]) for row in datasets(appendix=True)]
        self.assertCountEqual([(r["workload"], r["dataset"]) for r in q["cases"]], expected)
        self.assertEqual(set(q["sources"]), {k for k, _ in expected})
        for source in q["sources"].values():
            self.assertEqual(source["sha256"], file_digest(ROOT / (source["program"] + ".mec")))
        for suffix, size in (("", 14), ("-f32", 3)):
            a, b = (read(name + suffix)["runs"] for name in ("native", "resident"))
            self.assertEqual(len(a), size)
            self.assertEqual(len(b), size)
            for native, resident in zip(a, b):
                self.assertEqual(native["status"], "passed")
                self.assertEqual(resident["status"], "passed")
                self.assertEqual(native["source_sha256"], file_digest(ROOT / (native["program"] + ".mec")))
                for key in ("case", "source_sha256", "input_sha256", "output_sha256", "element", "shape"):
                    self.assertEqual(native[key], resident[key], (native["case"], key))

    def test_full_strict_cases_match_the_same_reference(self):
        for n in (1000, 10000, 100000):
            initial = read(f"dest-{n}")
            for name in (f"dest-{n}", f"repeat-{n}", f"multi-{n//1000}k"):
                data = read(name)
                with self.subTest(file=name):
                    self.assertEqual(data["n"], n)
                    self.assertEqual(n * n * data["steps"], 100_000_000_000)
                    self.assertEqual(data["workers"], 4)
                    self.assertEqual(data["input_sha256"], initial["input_sha256"])
                    self.assertEqual(data["futhark_sha256"], PROGRAMS["nbody"][1])
                    self.assertEqual(data["reference_output_sha256"], initial["reference_output_sha256"])
                    row, = data["runs"]
                    self.assertEqual(row["profile"], "strict")
                    self.assertEqual(row["status"], "passed")
                    self.assertEqual(row["cells"], 3 * n)
                    self.assertEqual(row["max_abs_error"], 0)
                    self.assertEqual(row["output_sha256"], data["reference_output_sha256"])
                    for program, obj in row["objects"].items():
                        directory = LEGACY if program == "nbody-destinations" else ROOT
                        self.assertEqual(obj["source_sha256"], file_digest(directory / (program + ".mec")))
                    if not name.startswith("multi-"):
                        self.assertEqual(data["schedule"], "destination")
                        self.assertEqual(set(row["objects"]), {"nbody-destinations", "nbody-step"})
                        self.assertEqual(row["objects"], initial["runs"][0]["objects"])
                    mech = statistics.mean(row["samples_seconds"])
                    ref = statistics.mean(data["futhark_multicore_samples_seconds"])
                    self.assertGreater(min(mech, ref), 0)

    def test_optimized_plan_selects_the_native_paths(self):
        plan = list(commands(Path("mech"), Path("cfal"), Path("out"), True))
        controls = list(commands(Path("mech"), Path("cfal"), Path("out"), False))
        self.assertEqual(controls, plan[:4])
        self.assertEqual([cmd[1].name for cmd in controls],
                         ["fused.py", "multicore.py", "compact.py", "packed.py"])
        self.assertEqual(controls[1][-7:], ["--threads", "4", "--scale", "1000", "3", "--samples", "35"])
        self.assertEqual([cmd[1].name for cmd in plan[4:]],
                         ["multicore.py"]*3 + ["packed.py", "grid.py"])
        for cmd in plan:
            if cmd[1].name in ("fused.py", "multicore.py"):
                self.assertEqual(cmd[cmd.index("--schedule")+1], "auto")

    def test_optimized_programs_match_sources_and_reference(self):
        data = read("optimized-compact")
        self.assertEqual({r["case"] for r in data["checks"]},
                         {"4x1", "4x4", "8x2", "square", "line", "split"})
        originals = {r["case"]: r for r in read("compact")["runs"]}
        self.assertEqual(len(data["runs"]), 4)
        for row in data["runs"] + data["checks"]:
            self.assertTrue(row["decoded_identical"])
            self.assertEqual(row["status"], "passed")
            self.assertEqual(file_digest(ROOT / (row["program"] + ".mec")), row["source_sha256"])
            self.assertLessEqual(row["max_abs_error"], 1e-12)
            if row["case"] in originals:
                old = originals[row["case"]]
                self.assertEqual(old["input_sha256"], row["input_sha256"])
                if row["kernel"] == "quickhull":
                    self.assertEqual(old["output_bits_sha256"], row["output_bits_sha256"])

    def test_packed_attention_has_two_products_and_all_row_operations(self):
        inputs = {r["dataset"]: r["input_sha256"] for r in read("qualification")["cases"]
                  if r["workload"] == "attention"}
        for name in ("packed", "packed-full"):
            data = read(name)
            self.assertEqual(data["threads"], 1)
            self.assertEqual(data["schedule_sha256"],
                             "7138497bd6da0657f8ec86210b4972b5887b15de4cca6e084991cb6dc20dcd01")
            self.assertEqual({r["case"] for r in data["checks"]}, {"uniform","rescale","mixed"})
            for row in data["checks"] + data["runs"]:
                self.assertEqual(row["status"], "passed")
                self.assertEqual(row["element"], "f32")
                n, d = row["shape"]
                self.assertEqual(row["cells"], n*d)
                for depth in (n,d):
                    tile = row["kernels"][f"product-{depth}"]
                    source = (LEGACY / "product.mec").read_text().replace(
                        ":8,64>", f":8,{depth}>").replace(":64,8>", f":{depth},8>")
                    self.assertEqual(tile["source_sha256"], digest(source.encode()))
                    self.assertEqual(tile["plan"]["tile"], [8, depth, 8])
                    self.assertGreater(tile["instructions"]["fmla.4s"], 0)
                for op in ("peak", "weight", "sum", "normalize"):
                    profile = "fold" if op in ("peak", "sum") else "map"
                    part = row["kernels"][op]
                    self.assertEqual(part["plan"]["profile"], profile)
                    self.assertEqual(part["source_sha256"], file_digest(LEGACY / (op+".mec")))
                if "archive_input_sha256" in row:
                    self.assertEqual(row["archive_input_sha256"], inputs[row["case"]])
                    self.assertEqual(row["max_abs_error"], 0)
            if data["full"]:
                self.assertEqual({r["case"] for r in data["runs"]}, set(inputs))
            else:
                self.assertLessEqual(data["runs"][0]["max_abs_error"], 2e-6)

    def test_resume_refuses_mismatched_programs_or_host(self):
        data = read("array-attention-full")
        self.assertEqual(resume_full(dict(data), data, 2), {r["case"] for r in data["runs"]})
        for field in ("driver_sha256", "system", "threads", "source_sha256", "reference_archive_sha256"):
            with self.assertRaises(ValueError):
                resume_full({**data,field:"wrong"}, data, 2)
        with self.assertRaises(ValueError):
            resume_full(dict(data), data, 3)
        data["runs"][0]["source_sha256"] = "wrong"
        with self.assertRaises(ValueError):
            resume_full(dict(data), data, 2)

    def test_original_sources_and_generated_schedules(self):
        hosts = set()
        for n in (1000, 10000, 100000):
            run, old = read(f"array-{n}"), read(f"dest-{n}")
            row, = run["runs"]
            first, = read(f"array-first-{n}")["runs"]
            self.assertEqual(first["output_sha256"], row["output_sha256"])
            self.assertEqual(first["objects"], row["objects"])
            self.assertEqual((run["schedule"], run["workers"]), ("auto", 4))
            for key in ("n", "steps", "system", "input_sha256", "reference_output_sha256"):
                self.assertEqual(run[key], old[key])
            self.assertEqual(row["output_sha256"], old["reference_output_sha256"])
            self.assertEqual(row["source_sha256"], file_digest(ROOT/"nbody.mec"))
            self.assertEqual(row["layout"]["schedule"], "stream-reduce")
            self.assertEqual(row["layout"]["scratch_bytes"], n*11*8)
            self.assertEqual(set(row["objects"]), {"array", "reduce", "update"})
            instructions = row["objects"]["reduce"]["instructions"]
            self.assertGreater(instructions["fsqrt.2d"], 0)
            self.assertEqual(instructions["fmla.2d"], 0)
            self.assertEqual(row["max_abs_error"], 0)
            hosts.add(row["host_sha256"])
        for suffix in ("", "-full"):
            current, old = read("array-attention"+suffix), read("packed"+suffix)
            if suffix:
                self.assertEqual(current["reference_archive_sha256"], file_digest(RUN/"packed-full.json"))
            baseline = {r["case"]: r for r in old["checks"]+old["runs"]}
            for row in current["checks"]+current["runs"]:
                self.assertEqual(row["status"], "passed")
                self.assertEqual(row["source_sha256"], file_digest(ROOT/"attention-f32.mec"))
                self.assertEqual(row["layout"]["schedule"], "row-products")
                self.assertEqual(row["layout"]["workers"], 1)
                self.assertEqual(row["layout"]["output_shape"], row["shape"])
                self.assertTrue({"array","mech_select","mech_total","mech_post","mech_transform"}
                                <= row["objects"].keys())
                for k in row["shape"]:
                    obj = row["objects"][f"mech_product_8_{k}_8"]
                    self.assertGreater(obj["instructions"]["fmla.4s"], 0)
                for key in ("input_sha256", "output_sha256"):
                    self.assertEqual(row[key], baseline[row["case"]][key])
                if "archive_input_sha256" in row:
                    self.assertEqual(row["archive_input_sha256"], baseline[row["case"]]["archive_input_sha256"])
                    self.assertEqual(row["futhark_c_samples_seconds"], baseline[row["case"]]["futhark_c_samples_seconds"])
                hosts.add(row["host_sha256"])
        self.assertEqual(len(hosts), 1)

    def test_repeat_includes_all_variable_cases_and_both_orders(self):
        from local import relative_error
        old = {r["case"]: r for r in read("packed-full")["runs"]}
        current = read("array-attention-full")
        cases = {r["case"] for r in current["runs"]
                 if any(relative_error(row["samples_seconds"]) > .03 for row in (old[r["case"]], r))}
        recheck = read("array-recheck")
        self.assertEqual({r["case"] for r in recheck["runs"]}, cases)
        for row in recheck["runs"]:
            self.assertEqual([t["schedule"] for t in row["trials"]], ["manual","auto","auto","manual"])
            self.assertEqual(row["output_sha256"], old[row["case"]]["output_sha256"])
            for trial in row["trials"]:
                self.assertEqual(len(trial["samples_seconds"]), 3)
                self.assertGreater(min(trial["samples_seconds"]), 0)

    def test_reject_mismatched_reference(self):
        from unittest.mock import patch
        old = read("packed-full")
        row = read("array-attention-full")["runs"][0]
        with patch("packed.platform.platform", return_value=old["system"]):
            self.assertEqual(archived_times(old, row, 2), row["futhark_c_samples_seconds"])
            for field in ("input_sha256", "output_sha256", "archive_input_sha256", "shape"):
                with self.assertRaises(ValueError):
                    archived_times(old, dict(row, **{field: "wrong"}), 2)
            with self.assertRaises(ValueError):
                archived_times(dict(old, system="other"), row, 2)

    def test_full_grids_share_an_object_and_match_the_archive(self):
        data = read("grid-full")
        self.assertEqual(data["source_sha256"], file_digest(ROOT / "multigrid-periodic.mec"))
        self.assertEqual(data["threads"], 1)
        hashes = {r["dataset"]: r["input_sha256"] for r in read("qualification")["cases"]
                  if r["workload"] == "mg"}
        self.assertEqual([r["dataset"] for r in data["runs"]], ["A", "B"])
        self.assertEqual(len({r["object_sha256"] for r in data["runs"]}), 1)
        for row in data["runs"]:
            self.assertEqual(row["status"], "passed")
            self.assertTrue(row["decoded_identical"])
            self.assertEqual(row["input_sha256"], hashes[row["dataset"]])
            self.assertIn("mgNAS",row["reference"])
            self.assertEqual(row["max_abs_error"], abs(row["output"]-row["expected"]))
            self.assertLessEqual(row["max_abs_error"], 1e-12)

    def test_short_runs_do_not_compare_different_worker_counts(self):
        for name in ("destinations", "fused", "symmetric"):
            for row in read(name)["runs"]:
                self.assertEqual(row["status"], "passed")
                self.assertEqual("futhark_c_samples_seconds" in row, row["threads"] == 1)
        for name in ("dest-1k-3", "multi-1k-3", "array-1k-3", "array-1k-3-repeat"):
            data = read(name)
            self.assertEqual(data["workers"], 4)
            ref = data["futhark_multicore_samples_seconds"]
            for row in data["runs"]:
                self.assertEqual(row["status"], "passed")
                self.assertEqual(len(row["samples_seconds"]), len(ref))
                self.assertGreater(min(ref + row["samples_seconds"]), 0)

    def test_short_automatic_runs_use_the_full_object_and_the_control_input(self):
        full, = read("array-1000")["runs"]
        control, = read("array-control")["runs"]
        for name, calls in (("array-1k-3", 35), ("array-1k-3-repeat", 350)):
            data = read(name)
            row, = data["runs"]
            self.assertEqual((data["n"], data["steps"], data["schedule"]), (1000, 3, "auto"))
            self.assertEqual(data["input_sha256"], control["input_sha256"])
            self.assertEqual(row["output_sha256"], control["output_sha256"])
            self.assertEqual(row["max_abs_error"], 0)
            self.assertEqual(len(row["samples_seconds"]), calls)
            for key in ("objects", "layout", "source_sha256", "host_sha256"):
                self.assertEqual(row[key], full[key])

    def test_nbody_schedule_repeats_match_both_archives(self):
        repeat = read("array-nbody-recheck")
        self.assertEqual([r["n"] for r in repeat["runs"]], list(STUDY))
        self.assertEqual(repeat["manual_driver_sha256"], read("packed-full")["driver_sha256"])
        for run in repeat["runs"]:
            n = run["n"]
            self.assertEqual(run["steps"], STUDY[n])
            self.assertEqual(repeat["driver_sha256"], read(f"array-{n}")["driver_sha256"])
            for prefix in ("array", "repeat"):
                archive = read(f"{prefix}-{n}")
                self.assertEqual(archive["input_sha256"], run["input_sha256"])
                self.assertEqual(archive["reference_output_sha256"], run["output_sha256"])
            manual, auto = trial_samples(run, 1)
            self.assertEqual((len(manual), len(auto)), (2, 2))

    def test_reject_unmatched_short_runs(self):
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            file = out / "array-1k-3.json"
            data = read("array-1k-3")
            for change in (dict(workers=1), dict(steps=100000), dict(schedule="destination"),
                           dict(reference_output_sha256="wrong"), dict(futhark_multicore_samples_seconds=[1])):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    file.write_text(json.dumps(dict(data, **change)))
                    generate(out)
            data["runs"][0] = dict(status="failed")
            file.write_text(json.dumps(data))
            generate(out)
            with (out / "local-ratios.csv").open() as result:
                self.assertEqual(list(csv.DictReader(result)), [])

    def test_reject_a_repeat_against_the_wrong_full_input(self):
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            for n in STUDY:
                for prefix in ("array", "repeat"):
                    file = f"{prefix}-{n}.json"
                    shutil.copyfile(RUN / file, out / file)
            data = read("array-nbody-recheck")
            first = data["runs"][0]
            for key in ("input_sha256", "output_sha256", "steps"):
                with self.subTest(key=key), self.assertRaises(ValueError):
                    data["runs"][0] = {**first, key: "wrong"}
                    (out / "array-nbody-recheck.json").write_text(json.dumps(data))
                    generate(out)

    def test_reject_malformed_order_or_times_in_schedule_comparison(self):
        trials = [dict(schedule=mode, samples_seconds=[i+1])
                  for i,mode in enumerate(("manual", "auto", "auto", "manual"))]
        self.assertEqual(trial_samples(dict(trials=trials), 1), ([1, 4], [2, 3]))
        for change in (dict(schedule="manual"), dict(samples_seconds=[]), dict(samples_seconds=[-1]),
                       dict(samples_seconds=[float("nan")])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                trial_samples(dict(trials=[trials[0], dict(trials[1], **change), *trials[2:]]), 1)

    def test_reports_regenerate_without_scoring_a_failed_result(self):
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            for file in RUN.glob("*.json"):
                shutil.copyfile(file, out / file.name)
            generate(out)
            for title in ("nbody-m1.md", "nbody-m1.csv", "mech.md", "local-ratios.csv", "published-relative.md", "scores.csv", "scorecard.md"):
                self.assertEqual((out / title).read_bytes(), (RUN / title).read_bytes(), title)
            with (out / "local-ratios.csv").open(newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertNotIn("multi-100k-fast.json", {r["evidence"] for r in rows})
            self.assertEqual({r["evidence"]: int(r["samples"]) for r in rows
                              if r["evidence"].startswith("array-1k-3")},
                             {"array-1k-3.json": 35, "array-1k-3-repeat.json": 350})
            for row in rows:
                self.assertEqual(float(row["mech_relative_to_mech"]), 1)
                self.assertAlmostEqual(float(row["futhark_relative_to_mech"]),
                                       float(row["mech_seconds"]) / float(row["futhark_seconds"]))

    def test_m1_only_measurements_use_equal_worker_counts_and_input_hashes(self):
        rows = collect(RUN)
        base = {(r["n"], r["steps"], r["workers"]):r["seconds"] for r in rows if r["language"] == "Mech"}
        self.assertEqual(len(base), 4)
        for r in rows:
            self.assertAlmostEqual(r["relative_to_mech"], base[r["n"],r["steps"],r["workers"]] / r["seconds"])
        reference = read('dest-1000')
        data = read('dace')
        trial = next(r for r in data['runs'] if r['full'] and r['n']==1000)
        self.assertTrue(same_problem(data, trial, reference))
        self.assertFalse(same_problem(dict(data, workers=1), trial, reference))
        self.assertFalse(same_problem(dict(data, system="other"), trial, reference))
        for key in ("input_sha256", "reference_output_sha256", "output_sha256", "cells", "steps", "status"):
            self.assertFalse(same_problem(data, {**trial, key: "invalid"}, reference), key)


if __name__ == "__main__":
    unittest.main()
