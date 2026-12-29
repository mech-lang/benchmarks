"""Check the archived source, both launch orders and both output contracts."""
import io
import json
import statistics
import unittest
from copy import deepcopy

from draft16_report import source
from hull_fusion import PBBS, ROOT, SOURCE, archive, digest, file_digest
from hull_fusion_report import validate, write

HERE = ROOT / "results/apple-m1-hull-fusion"


class FilteredHullTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "paired.json").read_text())

    def test_measured_source_and_ratios(self):
        program = SOURCE.read_text()
        self.assertEqual(sum(bool(s.strip()) and not s.lstrip().startswith("--")
                             for s in program.splitlines()), 48)
        self.assertIn("edge(a, m, left, #Peak(", program)
        self.assertNotIn("#Level", program)
        self.assertNotIn("#Walk", program)
        self.assertEqual(len(self.data["controls"]), 65)
        csv = io.StringIO()
        write(self.data, csv)
        self.assertEqual(csv.getvalue(), (HERE / "ratios.csv").read_text())

    def test_reject_incomplete_or_inconsistent_runs(self):
        for path, value in [
            (("source",), "quickhull-recursive-packed.mec"),
            (("build", "source_sha256"), ""),
            (("controls",), []),
            (("recursive_frames", 0, "indexed_scans"), []),
            (("runs", 0, "launches", 0, "same_corners"), False),
            (("runs", 0, "launches", 1, "ordered_sha256"), ""),
            (("runs", 0, "launches", 1, "first"), 0.0),
            (("runs", 0, "launches", 1, "repeat"), 0.0),
            (("runs", 1, "launches", 0, "program"), "mech"),
            (("runs", 2, "sac_over_mech", "first"), 100.),
        ]:
            with self.subTest(path=path):
                data = deepcopy(self.data)
                target = data
                for k in path[:-1]:
                    target = target[k]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    validate(data)

    def test_fixed_source_comparisons(self):
        report = json.loads((HERE / "diagnostic.json").read_text())
        previous = archive("apple-m1-hull-recursive/quickhull")
        legacy = archive("apple-m1-full-draft16/quickhull")["runs"][0]
        self.assertEqual(report["expanded"]["before"]["build"],
                         archive("apple-m1-full/quickhull-packed")["build"])
        self.assertEqual(report["expanded"]["after"]["build"]["worker_sha256"],
                         legacy["build"]["worker_sha256"])
        self.assertEqual(report["recursive"]["before"]["build"], previous["runs"][0]["build"])
        self.assertEqual(report["recursive"]["after"]["revision"], self.data["mech_revision"])
        self.assertEqual(report["recursive"]["after"]["build"]["driver_sha256"],
                         self.data["build"]["driver_sha256"])
        ref = {r["dataset"]: r["optimized_sha256"] for r in archive(PBBS)["runs"]}
        for variant, expected in [
            ("expanded", digest(source("quickhull", row=legacy))),
            ("recursive", file_digest(ROOT / "quickhull-recursive-packed.mec")),
        ]:
            group = report[variant]
            for side in ("before", "after"):
                self.assertEqual(group[side]["build"]["source_sha256"], expected)
                self.assertEqual(group[side]["build"]["host_sha256"], self.data["build"]["host_sha256"])
            self.assertCountEqual([r["dataset"] for r in group["runs"]], list(ref))
            for row in group["runs"]:
                order = [c["version"] for c in row["calls"]]
                self.assertEqual(order[0:2], order[3:1:-1])
                means = []
                for side in ("before", "after"):
                    calls = [c for c in row["calls"] if c["version"] == side]
                    self.assertEqual(len(calls), 2)
                    for c in calls:
                        self.assertEqual(c["ordered_sha256"], ref[row["dataset"]])
                    means.append(statistics.mean(c["seconds"][0] for c in calls))
                self.assertEqual(means[0] / means[1], row["before_over_after"])
