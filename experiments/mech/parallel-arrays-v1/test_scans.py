"""Verify the ordered CPU comparisons from the archived samples."""
import copy
import json
import math
import unittest

from hull_order_check import BASELINE
from run import digest
from scan_controls import body_cases, points
from scan_report import ARCHIVE, body_table, hull_table


class ScanTests(unittest.TestCase):
    def setUp(self):
        self.hull = json.loads((ARCHIVE / "quickhull.json").read_text())
        self.body = json.loads((ARCHIVE / "nbody.json").read_text())

    def test_documents(self):
        doc = (ARCHIVE / "README.md").read_text()
        self.assertIn(hull_table(self.hull), doc)
        self.assertIn(body_table(self.body), doc)
        self.assertEqual(self.hull["scans"], {
            "stable-filter": 35, "indexed-extremum": 17, "lexicographic-extrema": 1,
        })
        self.assertEqual([row["optimized_matched"] for row in self.body["runs"]], [False, False, True])

        for row in self.body["runs"]:
            code = row["objects"]["array"]["instructions"]
            self.assertEqual((code["fsqrt.2d"], code["fdiv.2d"]), (2, 6))

    def test_additional_controls(self):
        controls = json.loads((ARCHIVE / "controls.json").read_text())
        pins = controls["executables"]
        old = json.loads(BASELINE.read_text())
        earlier = json.loads((ARCHIVE.parent / "apple-m1-packed-rows/attention.json").read_text())
        self.assertEqual(pins["hull"], self.hull["build"]["worker_sha256"])
        self.assertEqual(pins["old_hull"], old["build"]["worker_sha256"])
        self.assertEqual(pins["driver"], self.body["driver_sha256"])
        self.assertEqual(pins["old_driver"], earlier["driver_sha256"])
        self.assertEqual([(r["kind"], r["n"], r["input_sha256"]) for r in controls["quickhull"]],
                         [(kind, n, digest(buf)) for kind, n, buf in points()])
        self.assertEqual([(r["kind"], r["n"], r["workers"]) for r in controls["nbody"]],
                         [(kind, n, w) for n in (264, 1016, 1000, 4096, 512, 514)
                          for w in ((1, 2, 3, 4) if n == 264 else (4,))
                          for kind, _ in body_cases(n)])

    def test_reject_hull_changes(self):
        for key, value in [
            ("ordered_sha256", "f" * 64),
            ("seconds", [1, math.inf]),
            ("seconds", [1]),
            ("program", "mech"),
        ]:
            data = copy.deepcopy(self.hull)
            data["runs"][0]["calls"][0][key] = value
            with self.assertRaises(ValueError):
                hull_table(data)
        for key in ("dataset", "input_sha256"):
            data = copy.deepcopy(self.hull)
            data["runs"][-1][key] = "wrong"
            with self.assertRaises(ValueError):
                hull_table(data)

    def test_reject_body_changes(self):
        for key, value in [
            ("steps", 0),
            ("strict_matched", False),
            ("input_sha256", "e" * 64),
            ("strict_sha256", "0" * 64),
            ("mech", [1.0, math.nan]),
        ]:
            data = copy.deepcopy(self.body)
            data["runs"][1][key] = value
            with self.assertRaises(ValueError):
                body_table(data)
