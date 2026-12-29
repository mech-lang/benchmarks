"""Check single-sample evidence without retiming anything."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from fp32_devices import ROOT, archive, cases, file_digest


class SinglePrecision(unittest.TestCase):
    def samples(self, name):
        grid = name == "multigrid"
        record = archive("apple-m1-fp32/" + name)
        self.assertEqual(record["workload"], name)
        self.assertEqual(record["workers"], 4)
        self.assertEqual([(r["label"], r["n"], r["steps"]) for r in record["runs"]],
                         list(cases(grid)))
        source = ROOT / (name + "-f32.mec")
        for row in record["runs"]:
            self.assertEqual(row["build"]["source_sha256"], file_digest(source))
            a, b = row["launches"]
            self.assertEqual({a["target"], b["target"]}, {"cpu4", "Apple M1"})
            self.assertEqual(a["sha256"], b["sha256"])
            self.assertRegex(a["sha256"], r"^[a-f0-9]{64}$")
            self.assertEqual(a["launches"], b["launches"])
            self.assertEqual(a["rms"], b["rms"])
            for run in (a, b):
                self.assertGreater(run["seconds"], 0)
                if run["target"] == "Apple M1":
                    self.assertGreater(run["submissions"], 0)
                    self.assertGreater(run["device_seconds"], 0)
                    self.assertLessEqual(run["device_seconds"], run["seconds"])
            yield row, a, b

    def test_nbody(self):
        for row, a, b in self.samples("nbody"):
            self.assertEqual(a["relative_l2"], b["relative_l2"])
            self.assertEqual(a["launches"], row["steps"] + 2)
            self.assertEqual(row["n"]**2 * row["steps"], 10_000_000_000)
            if row["n"] == 1000:
                self.assertGreater(a["relative_l2"], 0.99)
            else:
                self.assertLess(a["relative_l2"], 1e-6)

    def test_multigrid(self):
        refs = {r["dataset"]: r["reference"]
                for r in archive("apple-m1-grid-layout/multigrid")["runs"]}
        for row, a, b in self.samples("multigrid"):
            err = abs(a["rms"]/refs[row["label"]] - 1)
            self.assertEqual(err, a["relative_error"])
            self.assertEqual(err, b["relative_error"])
            self.assertLess(err, 1e-4)

    @unittest.skipUnless(os.environ.get("MECH_FP32_DRIVER"), "set MECH_FP32_DRIVER to check lowering")
    def test_specialization(self):
        with TemporaryDirectory() as work:
            folder = Path(work)

            def compile_source(source, shapes, controls, error=None):
                path = folder / "program.mec"
                path.write_text(source)
                p = subprocess.run([os.environ["MECH_FP32_DRIVER"], path, folder,
                                    json.dumps(shapes), json.dumps(controls)],
                                   capture_output=True, text=True, timeout=10)
                if error:
                    self.assertNotEqual(p.returncode, 0)
                    self.assertIn(error, p.stderr)
                else:
                    self.assertEqual(p.returncode, 0, p.stderr)
                    return json.loads((folder/"plan.json").read_text())["schedule"]

            grid = (ROOT/"multigrid-f32.mec").read_text()
            shape, controls = {"B": [1, 512]}, {"size": 8, "iterations": 4}
            self.assertEqual(compile_source(grid, shape, controls), "periodic-grid")
            compile_source(grid.replace("lane + 1u64", "lane + 2u64"), shape, controls,
                           "unverified periodic address")
            stream = (ROOT/"nbody-f32.mec").read_text()
            shape = {"P": [5, 3], "M": [5, 1]}
            self.assertEqual(compile_source(stream, shape, dict(count=5, iterations=2)),
                             "ordered-stream")
            compile_source(stream, shape, dict(count=4, iterations=2), "invalid stream dimensions")
