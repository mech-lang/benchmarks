"""Verify that the measured program is recursive and every launch is counted."""
import csv
import json
import unittest
from unittest.mock import patch

import draft16_report as report

RESULTS = report.ROOT / "results"
HERE = RESULTS / "apple-m1-hull-recursive"
GRID = RESULTS / "apple-m1-grid-layout"
PRIOR = RESULTS / "apple-m1-full-draft16"


class RecursiveHullTests(unittest.TestCase):
    def test_checked_in_source_and_identical_objects(self):
        with patch.object(report, "framed_source", side_effect=AssertionError("expanded traversal")):
            suite = report.read_suite(HERE, GRID, PRIOR)
            source = report.source("quickhull")
        self.assertEqual(source, (report.ROOT / report.RECURSIVE_HULL).read_bytes())
        self.assertIn(b"[edge(a, mid,", source)
        self.assertNotIn(b"#Level", source)
        self.assertNotIn(b"#Walk", source)
        hull = suite["quickhull"]
        self.assertEqual(len(hull["runs"][0]["controls"]), 65)
        checks = json.loads((HERE / "objects.json").read_text())
        self.assertEqual(checks["mech_revision"], hull["mech_revision"])
        with (HERE / "ratios.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 13)
        columns = [row for row in rows if row["program"] == "Quickhull"]
        for case, compiled, column in zip(hull["runs"], checks["runs"]["quickhull"],
                                          columns, strict=True):
            self.assertEqual(column["input"], case["dataset"])
            self.assertEqual(column["timed_compiler"], hull["mech_revision"])
            self.assertEqual(float(column["native_over_mech"]), case["ratio"])
            self.assertEqual(compiled["dataset"], case["dataset"])
            self.assertEqual(compiled["hashes"]["entry"], case["build"]["object_sha256"])
        for key, previous in (("multigrid", GRID), ("nbody", PRIOR), ("attention", PRIOR)):
            self.assertEqual(suite[key], json.loads((previous / f"{key}.json").read_text()))

    def test_short_fp64_example(self):
        data = json.loads((HERE / "short.json").read_text())
        rows = data["checks"] + data["runs"]
        self.assertEqual([r["case"] for r in rows],
                         ["square", "line", "split", "circle-1024", "rectangle-1024", "quadratic-1024"])
        source = report.file_digest(report.ROOT / "quickhull-recursive.mec")
        for row in rows:
            self.assertEqual(row["source_sha256"], source)
            self.assertEqual(row["object_sha256"], rows[0]["object_sha256"])
            self.assertEqual(row["status"], "passed")
            self.assertTrue(row["decoded_identical"])
            self.assertEqual(row["max_abs_error"], 0)

    def test_reject_changed_evidence(self):
        for key in ("source", "hash", "order", "program", "missing", "warmup", "omitted",
                    "out", "control", "object", "depth", "stack", "scan", "ratio"):
            with self.subTest(key=key):
                data = json.loads((HERE / "quickhull.json").read_text())
                row = data["runs"][0]
                launch = row["launches"][0]
                if key == "source":
                    row["source"] = "quickhull-packed.mec"
                elif key == "hash":
                    row["build"]["source_sha256"] = ""
                elif key == "order":
                    row["order"][0], row["order"][1] = row["order"][1], row["order"][0]
                elif key == "program":
                    launch["program"] = "pbbs"
                elif key == "missing":
                    row["launches"].pop()
                elif key == "warmup":
                    launch["warmup"] = 0
                elif key == "omitted":
                    launch["seconds"].pop()
                elif key == "out":
                    launch["ordered_sha256"] = ""
                elif key == "control":
                    row["controls"].pop()
                elif key == "object":
                    row["build"]["object_sha256"] = "different"
                elif key == "depth":
                    row["recursive_frames"][0]["depth"] += 1
                elif key == "stack":
                    row["stack_bytes"] = 0
                elif key == "scan":
                    row["recursive_frames"][0]["indexed_scans"].clear()
                elif key == "ratio":
                    row["ratio"] = 1 / row["ratio"]
                with self.assertRaises(ValueError):
                    report.validate("quickhull", data)
