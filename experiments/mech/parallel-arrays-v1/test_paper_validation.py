"""Keep the paper, paired test, and local comparisons on their own denominators."""
from copy import deepcopy
import csv
from decimal import Decimal
import json
import unittest

from check_paper_tables import appendix_case, compare, parse_rows
import grid_portability as grid
import grid_portability_report
import paper_validation as audit
from portability import datasets
from validation_hull import verify
from validation_samples import Measurement, RESULTS, STUDY, verify_bridge_change
from draft16_suite import archive


class PaperChecks(unittest.TestCase):
    def test_precision_and_rounding(self):
        paper = list(audit.paper_rows())
        self.assertEqual(len(paper), 36)
        self.assertEqual(audit.counts([r["tables_best"] for r in paper]),
                         dict(total=36, above_80=27, at_least_100=23, at_most_50=2))
        self.assertEqual(audit.counts([r["appendix_best"] for r in paper]),
                         dict(total=36, above_80=27, at_least_100=21, at_most_50=2))
        ties = [r["dataset"] for r in paper if r["tables_best"] == 1 > r["rounding_max"]]
        self.assertEqual(ties, ["1k", "10k"])
        possible = [(r["dataset"], r["target"]) for r in paper
                    if r["rounding_min"] <= audit.EIGHTY <= r["rounding_max"]]
        self.assertEqual(possible, [("C", "one core")])

    def test_strict_and_inclusive_boundaries(self):
        eighty = Decimal("0.8")
        self.assertEqual(audit.counts([eighty, Decimal("1")])["above_80"], 1)
        self.assertEqual(audit.paired_counts([eighty, Decimal("1")])["at_least_80"], 2)
        self.assertEqual(audit.counts([0.8])["above_80"], 0)
        self.assertEqual(audit.paired_counts([0.8])["at_least_80"], 1)
        self.assertFalse(audit.has_precision([1]*9, [1]*10))
        self.assertFalse(audit.has_precision([1]*9+[2], [1]*10))
        self.assertTrue(audit.has_precision([1]*10, [1]*10))

    def test_pdf_cells(self):
        self.assertEqual(appendix_case("𝑛-body", "𝑛 = 104 , 𝑡 = 103"),
                         ("nbody", "10k", (10000, 1000, None)))
        self.assertEqual(list(parse_rows("APL†§    25.8   —   560   text", 3)),
                         [("apl", ["25.8", "—", "560"])])
        row, = [r for r in datasets() if r["dataset"] == "8192-128"]
        compare("Table 8", row, "apl_1c", "25.8")
        with self.assertRaises(ValueError):
            compare("Table 8", row, "apl_cpu", "0.0")

    def test_nonpositive_or_unpaired_times(self):
        for values in ([], [float("nan")], [1, 1], [0], [-1]):
            with self.assertRaises(ValueError):
                Measurement("baseline", values, [1], "revision")
        with self.assertRaises(ValueError):
            Measurement("baseline", [1, 1, 1], [2, 2, 2], "revision", 2)
        with self.assertRaises(ValueError):
            Measurement("Metal", [1], [2], "revision", device_times=([1.1], [1]))
        grouped = Measurement("baseline", [1, 3, 4, 2], [4, 2, 3, 5], "revision", 2)
        self.assertEqual(grouped.observations(), ([2, 3], [3, 4]))


class LocalChecks(unittest.TestCase):
    def test_full_archive(self):
        output = json.loads(audit.verify(STUDY))
        self.assertEqual(output["m1_measured"],
                         dict(total=33, above_80=33, at_least_100=33, at_most_50=0))
        self.assertEqual(output["m1_pairs"], dict(total=10, at_least_80=10, at_least_100=10))
        self.assertEqual(output["m1_precision"],
                         dict(total=30, above_80=30, at_least_100=30, at_most_50=0))
        self.assertEqual(output["m1_pairs_precision"],
                         dict(total=10, at_least_80=10, at_least_100=10))
        self.assertEqual(output["m1_pairs_grouped_precision"],
                         dict(total=7, at_least_80=7, at_least_100=7))
        self.assertEqual(output["paper_single_source"],
                         dict(total=10, at_least_80=2, at_least_100=1))
        self.assertEqual(output["paper_allow_separate"]["at_least_80"], 4)
        self.assertEqual(sum(r["lines"] for r in audit.source_rows()), 153)
        with (STUDY/"m1.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 39)
        self.assertEqual({r["workload"] for r in rows if not r["ratio"]}, {"quickhull"})
        self.assertEqual([r["target"] for r in rows if r["status"] == "serial Mech only"],
                         ["four workers"]*3)
        self.assertEqual([r["target"] for r in rows if r["status"] == "no GPU baseline"],
                         ["Metal"]*3)
        self.assertEqual([(r["workload"], r["target"]) for r in rows if r["status"] == "preliminary"],
                         [("nbody", "one worker")]*3)
        for r in rows:
            if r["workload"] == "nbody" and r["target"] != "one worker":
                self.assertGreaterEqual(int(r["calls_each"]), 10)
                self.assertEqual(r["calls_each"], r["pairs"])
                self.assertEqual(r["grouped_precision"], "True")
                self.assertGreater(float(r["ratio_low_95"]), 1)
        with (STUDY/"sensitivity.csv").open() as stream:
            orders = [r for r in csv.DictReader(stream) if r["workload"] == "nbody"
                      and r["variant"] in ("Mech first", "baseline first", "new pairs only")]
        self.assertEqual(len(orders), 18)
        self.assertTrue(all(float(r["ratio"]) > 1 for r in orders))
        self.assertTrue(all(r["status"] == "passes" for r in rows if r["workload"] == "attention"))
        for r in rows:
            if r["ratio"]:
                self.assertAlmostEqual(float(r["ratio"]), float(r["baseline_s"])/float(r["mech_s"]))
                self.assertEqual(bool(r["device_ratio"]), r["target"] == "Metal")
                if r["target"] == "Metal":
                    self.assertAlmostEqual(float(r["device_ratio"]),
                                           float(r["baseline_device_s"])/float(r["mech_device_s"]))
                self.assertEqual(bool(r["ratio_low_95"]), int(r["pairs"]) >= 4)
                if r["ratio_low_95"]:
                    self.assertLess(float(r["ratio_low_95"]), float(r["ratio"]))
                    self.assertLess(float(r["ratio"]), float(r["ratio_high_95"]))
        with (RESULTS/"apple-m1-attention-draft16/ratios.csv").open() as stream:
            reference = [r for r in csv.DictReader(stream) if r["inputs"] == "uniform"]
        for row, ref in zip((r for r in rows if r["workload"] == "attention"), reference, strict=True):
            self.assertEqual(row["dataset"], ref["n"]+"-"+ref["d"])
            self.assertAlmostEqual(float(row["ratio_low_95"]), float(ref["lower"]))
            self.assertAlmostEqual(float(row["ratio_high_95"]), float(ref["upper"]))
        self.assertEqual(output["m1_measured"], output["m1_mean_rates"])

    def test_retained_grid_buffers(self):
        old = grid_portability_report.load(RESULTS/"apple-m1-grid-portability")["build"]
        new = json.loads((STUDY/"metal/build.json").read_text())
        verify_bridge_change(old, new)
        with self.assertRaises(ValueError):
            verify_bridge_change(old, old)
        for side in ("hand", "metal"):
            bad = deepcopy(new)
            key = "shader_sha256" if side == "hand" else "object_sha256"
            bad["builds"][side][key] = "changed"
            with self.assertRaises(ValueError):
                verify_bridge_change(old, bad)
        with (STUDY/"metal.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([(r["dataset"], r["version"]) for r in rows],
                         [(name, version) for name in grid.STUDY for version in ("before", "after")])
        for r in rows:
            build = old if r["version"] == "before" else new
            self.assertEqual(r["mech_revision"], build["mech_revision"])
            self.assertEqual(int(r["calls_each"]), 10)
            self.assertEqual(r["passes"], "True")
            for prefix in ("mech", "hand"):
                self.assertAlmostEqual(float(r[prefix+"_device_s"])+float(r[prefix+"_outside_s"]),
                                       float(r[prefix+"_s"]))
            self.assertAlmostEqual(float(r["ratio"]), float(r["hand_s"])/float(r["mech_s"]))
        before, after = rows[-2:]
        self.assertLess(float(before["high_95"]), 1)
        self.assertGreater(float(after["low_95"]), 1)
        self.assertLess(float(after["mech_outside_s"]), float(before["mech_outside_s"]))
        for order in ("hand_first", "mech_first"):
            self.assertGreater(float(after[order]), 1)

    def test_hull_identity_and_order(self):
        raw = json.loads((STUDY/"quickhull.json").read_text())
        self.assertEqual(set(verify(raw)), {"circle", "rectangle", "quadratic"})
        for update in (dict(program="pbbs"), dict(ordered_sha256="changed"), dict(seconds=[1])):
            bad = deepcopy(raw)
            bad["runs"][0]["launches"][0].update(update)
            with self.assertRaises(ValueError):
                verify(bad)

    def test_extensions(self):
        for target in ("cpu", "gpu"):
            for label in grid.STUDY:
                block = grid.order(target, label)[:4]
                actual = grid.order(target, label)+grid.order(target, label, supplement=True)
                self.assertEqual(actual, 5*block)
            data = grid_portability_report.load(RESULTS/"apple-m1-grid-portability")
            extra = json.loads((STUDY/f"extra-{target}.json").read_text())
            extra["runs"][0]["launches"].pop()
            with self.assertRaises(ValueError):
                grid_portability_report.verify_group(target, extra, data["build"],
                    archive("apple-m1-grid-layout/multigrid"), supplement=True)


if __name__ == "__main__":
    unittest.main()
