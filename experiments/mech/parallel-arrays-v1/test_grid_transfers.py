"""Verify the comparison includes the same program, inputs, outputs and object code."""
import csv
import json
import math
import unittest

import draft16_report as report
from grid_transfer_report import verify

CASES = report.ROOT / "results/apple-m1-grid-transfers"
EARLIER = report.ROOT / "results/apple-m1-full-draft16"


class GridTransferTests(unittest.TestCase):
    def setUp(self):
        self.full = json.loads((CASES / "multigrid.json").read_text())
        self.controls = json.loads((CASES / "grid-controls.json").read_text())

    def test_grid_comparison(self):
        rows = verify(self.full, self.controls)
        self.assertEqual([r[0] for r in rows], ["A", "B", "C"])
        self.assertIsNone(rows[-1][2])
        old = json.loads((EARLIER / "multigrid.json").read_text())
        for case, prior in zip(self.full["runs"], old["runs"], strict=True):
            self.assertLess(case["peak_payload_bytes"], prior["peak_payload_bytes"])

    def test_denominators_and_machine_code(self):
        suite = report.read_suite(CASES, EARLIER)
        hashes = json.loads((CASES / "objects.json").read_text())
        with (CASES / "ratios.csv").open() as f:
            table = list(csv.DictReader(f))
        self.assertEqual(len(table), 13)
        rows = iter(table)
        for key, run in suite.items():
            for recorded, emitted in zip(run["runs"], hashes["runs"][key], strict=True):
                row = next(rows)
                self.assertEqual(row["input"], str(recorded["dataset"]))
                self.assertEqual(row["timed_compiler"], run["mech_revision"])
                self.assertEqual(float(row["mech"]), 1)
                self.assertEqual(float(row["native_over_mech"]), recorded["ratio"])
                self.assertEqual(emitted["dataset"], recorded["dataset"])
                build = recorded["build"]
                if "objects" in build:
                    expected = {name: obj["object_sha256"] for name, obj in build["objects"].items()}
                else:
                    expected = {"entry": build["object_sha256"]}
                self.assertEqual(emitted["hashes"], expected)

    def test_missing_or_unmatched_evidence_fails(self):
        for reason in ("missing order", "wrong input", "wrong revision", "changed bit", "no dispatch",
                       "reversed order", "nonfinite", "different program", "wrong code"):
            data = json.loads((CASES / "grid-controls.json").read_text())
            if reason == "missing order":
                data["paired"].pop()
            elif reason == "wrong input":
                data["paired"][0]["input_sha256"] = "other"
            elif reason == "wrong revision":
                data["mech_revision"] = "other"
            elif reason == "changed bit":
                old = float.fromhex(data["runs"][0]["hybrid"]["result"])
                data["runs"][0]["hybrid"]["result"] = math.nextafter(old, math.inf).hex()
            elif reason == "no dispatch":
                data["nas"]["hybrid"]["metal_dispatches"] = {}
            elif reason == "reversed order":
                data["paired"][1]["order"].reverse()
            elif reason == "nonfinite":
                data["paired"][1]["checked"]["seconds"] = math.nan
            elif reason == "different program":
                data["builds"]["current"]["source_sha256"] = "other"
            elif reason == "wrong code":
                data["builds"]["current"]["object_sha256"] = "other"
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                verify(self.full, data)


if __name__ == "__main__":
    unittest.main()
