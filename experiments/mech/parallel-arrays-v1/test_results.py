"""Check the archived evidence. No toolchain, timing threshold or GPU required."""
import csv
import json
import shutil
import statistics
import tempfile
import unittest
from pathlib import Path

from portability import datasets
from run import ROOT, file_digest
from scorecard import generate
from upstream import PROGRAMS

RUN = ROOT / "results/apple-m1-qualification"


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
                        self.assertEqual(obj["source_sha256"], file_digest(ROOT / (program + ".mec")))
                    if not name.startswith("multi-"):
                        self.assertEqual(data["schedule"], "destination")
                        self.assertEqual(set(row["objects"]), {"nbody-destinations", "nbody-step"})
                        self.assertEqual(row["objects"], initial["runs"][0]["objects"])
                    mech = statistics.mean(row["samples_seconds"])
                    ref = statistics.mean(data["futhark_multicore_samples_seconds"])
                    self.assertAlmostEqual(row["mech_relative_speed"], ref / mech)

    def test_short_runs_do_not_compare_different_worker_counts(self):
        for name in ("destinations", "fused", "symmetric"):
            for row in read(name)["runs"]:
                self.assertEqual(row["status"], "passed")
                self.assertEqual("mech_relative_speed" in row, row["threads"] == 1)
        for name in ("dest-1k-3", "multi-1k-3"):
            data = read(name)
            self.assertEqual(data["workers"], 4)
            ref = data["futhark_multicore_samples_seconds"]
            for row in data["runs"]:
                self.assertEqual(row["status"], "passed")
                self.assertEqual(len(row["samples_seconds"]), len(ref))
                self.assertAlmostEqual(row["mech_relative_speed"],
                                       statistics.mean(ref) / statistics.mean(row["samples_seconds"]))

    def test_reports_regenerate_without_scoring_a_failed_result(self):
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            for file in RUN.glob("*.json"):
                shutil.copyfile(file, out / file.name)
            generate(out)
            for title in ("mech.md", "local-ratios.csv", "published-relative.md", "scores.csv", "scorecard.md"):
                self.assertEqual((out / title).read_bytes(), (RUN / title).read_bytes(), title)
            with (out / "local-ratios.csv").open(newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertNotIn("multi-100k-fast.json", {r["evidence"] for r in rows})
            for row in rows:
                self.assertAlmostEqual(float(row["mech_relative_speed"]),
                                       float(row["futhark_seconds"]) / float(row["mech_seconds"]))


if __name__ == "__main__":
    unittest.main()
