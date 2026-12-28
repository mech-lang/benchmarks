"""Check the three-target table, including the numerical and identity guards."""

import copy
import csv
import json
import math
from pathlib import Path
import tempfile
import unittest

from run import file_digest
from attention_portability import (ARCHIVE, DRAFT16, GPU, MODES, RESULTS, TARGETS,
                                   audit, bounds_table, compare,
                                   cpu_pairs, elapsed, extensions, gpu_pairs, load, multicore, paired_interval,
                                   scores, table)


class AttentionTeams(unittest.TestCase):
    def test_recorded_table(self):
        self.check_table(RESULTS, GPU)

    def test_checked_table(self):
        self.check_table(DRAFT16, DRAFT16)
        report = (DRAFT16 / "README.md").read_text()
        self.assertIn(bounds_table(DRAFT16), report)
        self.assertIn(extensions(DRAFT16), report)

    def check_table(self, folder, gpu):
        audit(folder)
        rows = scores(folder, gpu)
        expected = {(n, d, mode, target)
                    for n, d in ((16384, 64), (32768, 64), (16384, 128), (8192, 128))
                    for target in TARGETS for mode in MODES}
        self.assertEqual(len(rows), 24)
        self.assertEqual({(r["n"], r["d"], r["inputs"], r["target"]) for r in rows}, expected)
        with (folder / "ratios.csv").open() as src:
            for row, saved in zip(rows, csv.DictReader(src), strict=True):
                for k, v in row.items():
                    if isinstance(v, float):
                        self.assertAlmostEqual(float(saved[k]), v, places=10)
                    else:
                        self.assertEqual(saved[k], str(v))
        readme = (folder / "README.md").read_text()
        for mode in MODES:
            self.assertIn(table(rows, mode), readme)
        self.assertIn(multicore(rows, folder), readme)
        self.assertIn(elapsed(rows), readme)

    def test_does_not_reject_a_loss_or_invert_speed(self):
        # Each CPU pair counts once in the interval despite having three calls.
        for scale in [.5, 1., 2.]:
            pairs = [dict(mech=[2., 2., 2.], native=[2*scale]*3,
                          order=["native", "mech"] if i % 2 else ["mech", "native"])
                     for i in range(4)]
            row = compare(pairs)
            self.assertEqual(row["calls"], 12)
            for k in ["median", "native", "native_first", "mech_first", "lower", "upper"]:
                self.assertAlmostEqual(row[k], scale)
        a = [1., .98, 1.03, .99]
        b = [.98, 1., .99, 1.03]
        low, high = paired_interval(a, b)
        self.assertLess(low, 1)
        self.assertGreater(high, 1)
        ratios = paired_interval(b, a)
        self.assertAlmostEqual(low, 1/ratios[1])
        self.assertAlmostEqual(high, 1/ratios[0])

    def test_reject_changed_cpu_cases(self):
        cpu = json.loads((RESULTS / "cpu-4.json").read_text())["runs"][0]["uniform"]
        prior = json.loads(ARCHIVE.read_text())["runs"][0]["uniform"]
        changed = []
        for key, val in (("input_sha256", "0"*64), ("max_abs_error", math.nan),
                         ("pairs", cpu["pairs"][:-1]), ("native_relative_time", .5)):
            changed.append(dict(cpu, **{key: val}))
        reordered = copy.deepcopy(cpu)
        reordered["pairs"][0]["order"].reverse()
        changed.append(reordered)
        invalid = copy.deepcopy(cpu)
        invalid["pairs"][0]["mech"][0] = math.inf
        changed.append(invalid)
        for item in changed:
            with self.assertRaises(ValueError):
                cpu_pairs(item, prior, 0)

    def test_reject_different_gpu_oracle(self):
        gpu = json.loads((GPU / "attention-full-mixed.json").read_text())
        prior = json.loads(ARCHIVE.read_text())["runs"][0]
        row = gpu["runs"][0]
        with self.assertRaises(ValueError):
            gpu_pairs(row, prior["uniform"], gpu["samples"])
        row["max_abs_error"]["mech_native"] = 2.1e-6
        with self.assertRaises(ValueError):
            gpu_pairs(row, prior["mixed"], gpu["samples"])

    def test_recompilation(self):
        for folder, gpu, name in ((RESULTS, GPU, "generalized"), (DRAFT16, DRAFT16, "recompiled")):
            measured = json.loads((folder / "controls.json").read_text())
            checked = json.loads((folder / f"{name}.json").read_text())
            for key in ("matched_shapes", "rectangular", "source_sha256"):
                self.assertEqual(checked[key], measured[key])
            self.assertEqual(checked["measured_driver_sha256"], measured["driver_sha256"])
            self.assertNotEqual(checked["driver_sha256"], measured["driver_sha256"])
            reports = {f"cpu-{workers}.json": file_digest(folder / f"cpu-{workers}.json")
                       for workers in (1, 4)}
            reports["gpu"] = file_digest(gpu / "attention-full-uniform.json")
            self.assertEqual(checked["matched_reports"], reports)

    def test_reject_changed_rectangles(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            (folder / "cpu-1.json").write_bytes((RESULTS / "cpu-1.json").read_bytes())
            for key, value in (("source_sha256", "changed"), ("schedule", "stream"),
                               ("max_error_cpu", math.nan), ("max_error_gpu", 1.0)):
                data = json.loads((RESULTS / "controls.json").read_text())
                data["rectangular"][-1][key] = value
                (folder / "controls.json").write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    audit(folder)

    def test_reject_changed_sources_and_controls(self):
        names = ["cpu-1.json", "cpu-4.json", "cpu-4-repeat.json"]
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            for name in names[:2]:
                (folder / name).write_bytes((RESULTS / name).read_bytes())
            doc = json.loads((RESULTS / names[-1]).read_text())
            for key in ("driver_sha256", "source_sha256", "mech_revision", "native", "workers"):
                (folder / names[-1]).write_text(json.dumps(dict(doc, **{key: "changed"})))
                with self.assertRaises(ValueError):
                    load(folder, GPU)


if __name__ == "__main__":
    unittest.main()
