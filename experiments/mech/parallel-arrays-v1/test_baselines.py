"""The published M1 comparison can be checked without rerunning the workloads."""

import json
import math
import shutil
import statistics
import tempfile
import unittest
from pathlib import Path

from baseline_cpu import framed_source
from baseline_report import FILES, collect, generate, key, verify
from portability import datasets
from run import ROOT

ARCHIVE = ROOT / "results/apple-m1-baselines"


def read(kernel):
    return json.loads((ARCHIVE / FILES[kernel]).read_text())


class BaselineTests(unittest.TestCase):
    def test_full_calls_and_normalization(self):
        observed = collect(ARCHIVE)
        primary = [r for r in observed if r["variant"] == "optimized"]
        self.assertEqual(
            [(r["workload"], r["dataset"]) for r in primary],
            [(r["workload"], r["dataset"]) for r in datasets(True)],
        )
        self.assertEqual(len(primary), 13)
        for row in observed:
            kernel = row["workload"]
            (src,) = [r for r in read(kernel)["runs"] if key(kernel, r) == row["dataset"]]
            self.assertEqual(row["workers"], 4 if kernel == "nbody" else 1)
            self.assertEqual(row["calls"], 2)
            self.assertEqual(row["mech_relative_to_mech"], 1)
            self.assertAlmostEqual(
                row["baseline_relative_to_mech"],
                statistics.mean(src["mech"]) / statistics.mean(src[row["variant"]]),
            )

    def test_fast_math_failures_remain_visible(self):
        rows = collect(ARCHIVE)
        self.assertEqual(
            [
                (r["workload"], r["dataset"], r["variant"])
                for r in rows
                if r["validation"] == "timing only"
            ],
            [("nbody", "1k", "optimized"), ("nbody", "10k", "optimized")],
        )
        self.assertEqual(
            [r["dataset"] for r in rows if r["variant"] == "strict"], ["1k", "10k", "100k"]
        )

    def test_validated_outputs_required(self):
        changes = {
            "mg": ("mech_residual", math.nan),
            "attention": ("input_sha256", "0" * 64),
            "quickhull": ("mech_sha256", "0" * 64),
            "nbody": ("optimized_max_abs_error", 0),
        }
        for kernel, (field, value) in changes.items():
            with self.subTest(kernel=kernel):
                report = read(kernel)
                first = dict(report["runs"][0])
                first[field] = value
                with self.assertRaises(ValueError):
                    verify(kernel, report, first, "optimized")

    def test_rebuild_and_reject_mismatched_samples(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            for file in FILES.values():
                shutil.copyfile(ARCHIVE / file, tmp / file)
            generate(tmp)
            for file in ("comparison.csv", "comparison.md"):
                self.assertEqual((tmp / file).read_bytes(), (ARCHIVE / file).read_bytes())
            path = tmp / FILES["nbody"]
            for change in ("workers", "count", "duplicate", "nan", "version"):
                with self.subTest(change=change):
                    data = read("nbody")
                    if change == "workers":
                        data["workers"] = 1
                    if change == "count":
                        data["runs"][0]["mech"].pop()
                    if change == "duplicate":
                        data["runs"].append(data["runs"][0])
                    if change == "nan":
                        data["runs"][0]["optimized"][0] = math.nan
                    if change == "version":
                        data["mech_revision"] = "other"
                    path.write_text(json.dumps(data))
                    with self.assertRaises(ValueError):
                        collect(tmp)

    def test_frame_expansion_has_dynamic_fallback(self):
        text = framed_source(16)
        self.assertEqual(text.count("part := #Walk("), 1)
        self.assertEqual(text.count("part := #Level"), 16)
        self.assertIn("part := #LevelP(l, r, side)", text)
        self.assertIn("-> :Edge(a, pivot, left, push(", text)
