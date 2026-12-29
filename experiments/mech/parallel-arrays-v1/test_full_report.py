import csv
import json
import struct
import tempfile
import unittest
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import full_report as report
import paper_results
from m1_references import compare_hull, corners
from m1_sac_hull import parse_output
from portability import datasets, per_target


class PublishedTests(unittest.TestCase):
    def test_all_cells_and_denominators(self):
        rows = paper_results.read_paper()
        self.assertEqual(len(rows), 39 * 6)
        self.assertEqual(sum(bool(r["mean"]) for r in rows), 196)
        self.assertEqual(sum(bool(r["peak_mib"]) for r in rows), 151)
        self.assertEqual(sum(bool(r["mean"]) and r["program"] == "baseline" for r in rows), 36)
        for row in rows:
            if row["mean"]:
                self.assertLessEqual(float(row["ci_low"]), float(row["mean"]))
                self.assertLessEqual(float(row["mean"]), float(row["ci_high"]))
            if row["target"] == "gpu" and row["workload"] == "quickhull":
                self.assertFalse(row["relative_to_baseline"])
        self.assertEqual(sum(x >= 1 for x in per_target(datasets())), 23)
        self.assertEqual(sum(x >= 1 for x in per_target(datasets(True))), 21)

    def test_speed_direction(self):
        paper = {(r["dataset"], r["target"], r["program"]): r for r in paper_results.read_paper()}
        self.assertAlmostEqual(float(paper["circle", "1c", "sac"]["relative_to_baseline"]), 3.14 / 2.16)
        self.assertAlmostEqual(float(paper["1k", "1c", "sac"]["relative_to_baseline"]), 19.32 / 18.94)
        self.assertEqual(report.units(report.INPUTS["quadratic"], 3.1), 3.1)
        self.assertAlmostEqual(report.units(report.INPUTS["1k"], 1), 1901.2)
        self.assertAlmostEqual(report.units(report.INPUTS["A"], 1), 58 * 4 * 256**3 / 1e9)
        self.assertAlmostEqual(report.units(report.INPUTS["8192-128"], 1), 8192**2 * 517 / 1e9)

    def test_reject_mislabelled_paper_values(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "paper.csv"
            rows = paper_results.read_paper()
            rows[0]["unit"] = "s"
            paper_results.write_csv(path, rows)
            with self.assertRaises(ValueError):
                paper_results.read_paper(path)

    def test_ordered_pbbs_coordinates(self):
        with tempfile.TemporaryDirectory() as folder:
            points = Path(folder) / "test"
            points.write_bytes(struct.pack("<IIIIII", 4, 9, 2, 0, 7, 3))
            pairs = b"b\x02\x02 f64" + struct.pack("<qqdddd", 2, 2, 7, 3, 4, 9)
            self.assertTrue(compare_hull(points, struct.pack("<II", 2, 0), pairs)["matched"])
            self.assertFalse(compare_hull(points, struct.pack("<II", 0, 2), pairs)["matched"])
            with self.assertRaises(ValueError):
                compare_hull(points, struct.pack("<II", 2, 0), pairs[:-1])
            log = "Found 2 elemens on the hull\nelapsed 3.14 s\n"
            indices = struct.pack("<II", 2, 0)
            self.assertTrue(parse_output(points, indices, b"7 3\n4 9\n", log)["matched"])
            self.assertFalse(parse_output(points, indices, b"4 9\n7 3\n", log)["matched"])
            with self.assertRaises(ValueError):
                parse_output(points, indices, b"7 3\n4", log)


    def test_collinear_edge_samples(self):
        def pairs(*values):
            return struct.pack(f"<{len(values)}d", *values)
        expected = corners(pairs(0, 0, 0, 3, 4, 3, 4, 0))
        self.assertEqual(corners(pairs(0, 0, 0, 1, 0, 3, 4, 3, 4, 0, 2, 0)), expected)
        for bad in [(0, 0, 0, 2, 0, 1, 4, 3, 4, 0), (0, 0, 0, 1.5, 4, 3, 4, 0),
                    (0, 0, 0, 3, 0, 3, 4, 0), (0, 0, 4, 0, 4, 3, 0, 3)]:
            with self.assertRaises(ValueError):
                corners(pairs(*bad))


class LocalTests(unittest.TestCase):
    def test_one_worker_and_four(self):
        rows = report.local_rows()
        self.assertEqual(len(rows), 22)
        for count in (1, 4):
            chosen = [r for r in rows if r["workers"] == count and r["variant"] == "optimized"]
            self.assertEqual(len(chosen), 13 if count == 1 else 3)
            self.assertEqual({r["dataset"] for r in chosen if r["validation"] == "timing only"}, {"1k", "10k"})
            for row in chosen:
                self.assertEqual(row["calls"], len(row["mech_samples"]))
                self.assertEqual(row["calls"], len(row["baseline_samples"]))
                self.assertAlmostEqual(row["mech_relative_to_baseline"],
                                       mean(row["baseline_samples"]) / mean(row["mech_samples"]))
                self.assertAlmostEqual(row["baseline_relative_to_mech"] * row["mech_relative_to_baseline"], 1)
                if row["workload"] == "nbody":
                    strict, = [r for r in rows if r["dataset"] == row["dataset"] and r["workers"] == count
                               and r["variant"] == "strict"]
                    self.assertEqual(strict["mech_samples"], row["mech_samples"])
                    self.assertEqual(strict["validation"], "exact")
        self.assertEqual([r["calls"] for r in rows if r["workload"] == "mg"], [10, 14, 6])
        self.assertEqual(sum(r["calls"] for r in rows if r["workload"] == "attention"), 16)
        self.assertEqual(sum(r["calls"] for r in rows if r["workload"] == "quickhull"), 12)

    def test_reject_unmatched_nbody(self):
        read = report.load

        def changed(path):
            data = read(path)
            if path.name == "nbody-1c.json":
                data["runs"][0]["calls"][0]["output_sha256"] = "0" * 64
            return data

        with patch.object(report, "load", changed), self.assertRaisesRegex(ValueError, "different N-body result"):
            report.local_rows()

    def test_keep_language_inputs_separate(self):
        rows = report.language_rows(report.local_rows())
        self.assertEqual(len(rows), 58)
        self.assertEqual(sum(r['program'] == 'DaCe' and r['workers'] == 1 for r in rows), 7)
        self.assertEqual({(r["program"], r["dataset"]) for r in rows if not r["calls"]},
                         {("Futhark", "C"), ("SaC", "C"), ("Futhark", "quadratic")})
        self.assertEqual([(r["program"], r["dataset"]) for r in rows if r["validation"] == "same corners"],
                         [("SaC", "quadratic")])
        self.assertEqual(sum(r["program"] != "Mech" and r["mech_speedup"] is not None for r in rows), 42)
        self.assertEqual([r["calls"] for r in rows if r["program"] == "SaC"
                          and report.INPUTS[r["dataset"]]["workload"] == "quickhull"], [3, 3, 3])
        for r in rows:
            if r["profile"] == "signed masses":
                self.assertEqual(r["workers"], 4)
                self.assertEqual(report.INPUTS[r["dataset"]]["workload"], "nbody")
            else:
                self.assertEqual(r["workers"], 1)
                self.assertNotEqual(report.INPUTS[r["dataset"]]["workload"], "nbody")
            if r["validation"] == "timing only" or not r["calls"]:
                self.assertIsNone(r["relative_to_mech"])
                self.assertIsNone(r["mech_speedup"])
            else:
                self.assertAlmostEqual(r["relative_to_mech"] * r["mech_speedup"], 1)

    def test_additional_measurements(self):
        rows = report.local_rows()
        additional = list(report.additional_rows(rows, report.FULL))
        self.assertEqual(len(additional), 19)
        times = {r["dataset"]: r["mech_seconds"] for r in rows if r["workload"] != "nbody"}
        for item in additional:
            if item["relative_to_mech"] is not None:
                self.assertAlmostEqual(item["relative_to_mech"], times[item["dataset"]] / item["seconds"])

    def test_detect_incorrect_additional_results(self):
        read = report.load
        local = report.local_rows()
        for file, field, value in [("sac-attention.json", "errors", 1),
                                   ("dace-mg.json", "residual", 0.5),
                                   ("sac-quickhull.json", "pbbs_sha256", ""),
                                   ("sac-quickhull-quadratic-recheck.json", "corners_sha256", "")]:
            def changed(path):
                data = read(path)
                if path.name == file:
                    data["runs"][0]["calls"][0][field] = value
                return data
            with self.subTest(file=file), patch.object(report, "load", changed), self.assertRaises(ValueError):
                list(report.additional_rows(local, report.FULL))

    def test_reject_changed_scan_evidence(self):
        read = report.load
        for file in ("scan-controls.json", "fused-controls.json", "packed-controls.json", "sac-quickhull-geometry.json"):
            def changed(path):
                data = read(path)
                if path.name == file:
                    if "checks" in data:
                        data["checks"][0]["corners_sha256"] = "0" * 64
                    else:
                        data["executables"]["hull"] = "0" * 64
                return data
            with self.subTest(file=file), patch.object(report, "load", changed), self.assertRaises(ValueError):
                report.language_rows(report.local_rows())

    def test_packed_hull_evidence(self):
        read = report.load
        for field in ("host_sha256", "object_sha256", "source_sha256"):
            def changed(path):
                data = read(path)
                if path.name == "quickhull-packed.json":
                    data["build"][field] = "0" * 64
                return data
            with self.subTest(field=field), patch.object(report, "load", changed), self.assertRaises(ValueError):
                report.local_rows()

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            for path in report.FULL.iterdir():
                if path.suffix == ".json" or path.name == "paper.csv":
                    (tmp / path.name).write_bytes(path.read_bytes())
            report.report(tmp)
            for name in ("local.csv", "languages.csv", "comparison.md", "index.html"):
                self.assertEqual((tmp / name).read_bytes(), (report.FULL / name).read_bytes())
            html = (tmp / "index.html").read_text()
            payload = html.split('id="measurements" type="application/json">')[1].split('</script>')[0]
            self.assertEqual(json.loads(payload)["paper"], paper_results.read_paper())
            with (tmp / "local.csv").open() as stream:
                self.assertEqual(len(list(csv.DictReader(stream))), 22)
