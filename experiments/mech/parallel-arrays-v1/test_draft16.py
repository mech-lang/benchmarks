"""Make missing inputs, inconsistent denominators and stale objects fail the report."""
import csv
import json
import math
import unittest

import draft16_report as report

FOLDER = report.ROOT / "results/apple-m1-full-draft16"


class Draft16Tests(unittest.TestCase):
    def test_all_full_inputs_and_objects(self):
        suite = report.read_suite(FOLDER)
        with (FOLDER / "ratios.csv").open() as f:
            ratios = list(csv.DictReader(f))
        checks = json.loads((FOLDER / "objects.json").read_text())
        self.assertEqual(len(ratios), 13)
        prior = json.loads((FOLDER / "multigrid-original.json").read_text())
        for before, after in zip(prior["runs"], suite["multigrid"]["runs"], strict=True):
            self.assertLess(after["peak_payload_bytes"], before["peak_payload_bytes"])
            self.assertEqual(before["residual"].hex(), after["residual"].hex())
        column = iter(ratios)
        for key, data in suite.items():
            for case, compiled in zip(data["runs"], checks["runs"][key], strict=True):
                ratio = next(column)
                self.assertEqual(ratio["input"], str(case["dataset"]))
                self.assertEqual(ratio["timed_compiler"], data["mech_revision"])
                self.assertEqual(float(ratio["mech"]), 1.0)
                self.assertEqual(float(ratio["native_over_mech"]), case["ratio"])
                self.assertEqual(case["dataset"], compiled["dataset"])
                build = case["build"]
                if "objects" in build:
                    expected = {k: v["object_sha256"] for k, v in build["objects"].items()}
                else:
                    expected = {"entry": build["object_sha256"]}
                self.assertEqual(compiled["hashes"], expected)

    def test_inconsistent_evidence_rejected(self):
        for change in ("incomplete", "inverse", "bad_time", "different_program", "different_input",
                       "bad_result", "different_control", "wrong_workers", "dirty_compiler"):
            data = json.loads((FOLDER / "multigrid.json").read_text())
            row = data["runs"][0]
            if change == "incomplete":
                data["runs"].pop()
            if change == "inverse":
                row["ratio"] = 1/row["ratio"]
            if change == "bad_time":
                row["native"][0] = float("inf")
            if change == "different_program":
                row["build"]["source_sha256"] = "other"
            if change == "different_input":
                row["input_sha256"] = "other"
            if change == "different_control":
                row["native_sha256"] = "other"
            if change == "bad_result":
                row["residual"] *= 2
            if change == "wrong_workers":
                data["workers"] = 4
            if change == "dirty_compiler":
                data["compiler_diff"] = "other"
            with self.subTest(change=change), self.assertRaises(ValueError):
                report.validate("multigrid", data)

    def test_checked_cpu_and_metal(self):
        grid = json.loads((FOLDER / "grid-controls.json").read_text())
        self.assertEqual(grid["source_sha256"], report.file_digest(report.ROOT/"multigrid.mec"))
        self.assertEqual(grid["builds"]["compact"]["source_sha256"], report.digest(report.source("multigrid")))
        self.assertFalse(grid["builds"]["checked"]["grids"])
        for key in ("fused", "hybrid", "compact", "compact_hybrid"):
            build = grid["builds"][key]
            self.assertTrue(build["decoded_identical"])
            self.assertTrue(any(0 < g["required_checks"] < g["checked_nodes"] for g in build["grids"]))
            self.assertTrue(all(g["metal"] == key.endswith("hybrid") for g in build["grids"]))
        self.assertTrue(any(g["saved_vector_ops"] > 0 for g in grid["builds"]["fused"]["grids"]))
        self.assertEqual({(r["n"], r["cycles"], r["kind"]) for r in grid["runs"]},
                         {(n, c, k) for n in [4, 8, 16, 32, 64, 128] for c in [1, 2, 4, 7]
                          for k in ["asymmetric", "mixed"]})
        for row in grid["runs"] + [grid["nas"]]:
            for key in ("fused", "compact", "hybrid", "compact_hybrid"):
                self.assertEqual(row["checked"]["result"], row[key]["result"])
                if key.endswith("hybrid"):
                    self.assertGreater(row[key]["metal_dispatches"][str(row["n"])], 0)
        nas = grid["nas"]
        self.assertEqual((nas["n"], nas["cycles"]), (256, 4))
        for key in ("earlier", "rewrite"):
            self.assertEqual(nas[key]["result"], nas["checked"]["result"])
        self.assertLess(nas["compact"]["peak_bytes"], nas["earlier"]["peak_bytes"])
        self.assertTrue(math.isclose(float.fromhex(nas["checked"]["result"]), nas["reference"], rel_tol=1e-8))
        streams = json.loads((FOLDER / "metal-streams.json").read_text())
        self.assertEqual({(r["program"], r["n"], r["steps"]) for r in streams["runs"]},
                         {(s, n, t) for s in ["nbody-openmp.mec", "nbody.mec"]
                          for n, t in [(17, 0), (17, 3), (128, 5), (1000, 2)]})
        for row in streams["runs"]:
            self.assertEqual(row["source_sha256"], report.file_digest(report.ROOT / row["program"]))
            self.assertEqual(row["cpu_sha256"], row["gpu_sha256"])
            self.assertGreater(row["gpu_seconds"], 0)


if __name__ == "__main__":
    unittest.main()
