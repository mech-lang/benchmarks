"""Keep the full grid comparisons tied to the measured inputs and targets."""
import io
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from grid_portability import ROOT, check_metal_files, metal_events
from run import digest
from grid_portability_report import load, summarize, write

RESULTS = ROOT/"results/apple-m1-grid-portability"


class GridPortability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(RESULTS)

    def test_archive(self):
        table = io.StringIO()
        write(self.data, table)
        self.assertEqual(table.getvalue(), (RESULTS/"ratios.csv").read_text())

    def test_initial_allocations(self):
        before = load(RESULTS/"initial")
        table = io.StringIO()
        write(before, table)
        self.assertEqual(table.getvalue(), (RESULTS/"initial"/"ratios.csv").read_text())
        self.assertEqual(before["controls"], self.data["controls"])
        for target in ("one", "team", "metal", "hand"):
            key = "shader_sha256" if target == "hand" else "object_sha256"
            self.assertEqual(before["build"]["builds"][target][key],
                             self.data["build"]["builds"][target][key])
        for key in ("source_sha256", "bridge_sha256", "arithmetic_sha256", "worker_source_sha256"):
            self.assertEqual(before["build"][key], self.data["build"][key])

    def reject(self, change):
        data = deepcopy(self.data)
        change(data)
        with self.assertRaises(ValueError):
            summarize(data)

    def test_must_check_every_target(self):
        self.reject(lambda d: d["controls"][-1]["results"].update(team=0))
        self.reject(lambda d: d["controls"].pop())
        self.reject(lambda d: d["build"]["builds"]["metal"].update(decoded_identical=False))
        self.reject(lambda d: d["build"]["builds"]["team"].update(source_sha256="altered"))

    def test_cpu_teams_and_order(self):
        self.reject(lambda d: d["cpu"]["runs"][0]["launches"][0].update(verified=False))
        self.reject(lambda d: d["cpu"]["runs"][0]["launches"][1].update(workers=1))
        self.reject(lambda d: d["cpu"]["runs"][2]["launches"][1].update(batches=0))
        self.reject(lambda d: d["cpu"]["runs"][1]["launches"].pop())
        self.reject(lambda d: d["cpu"]["runs"][0]["launches"][0].update(seconds=float("nan")))

    def test_every_gpu_level_and_exact_residual(self):
        self.reject(lambda d: d["gpu"]["runs"][2]["launches"][0]["dispatches"].pop("512/4"))
        self.reject(lambda d: d["gpu"]["runs"][2]["launches"][0]["dispatches"].pop("4/3"))
        self.reject(lambda d: d["gpu"]["runs"][2]["launches"][0].update(gpu_seconds=-1))
        self.reject(lambda d: d["gpu"]["runs"][0]["launches"][1].update(result="0x0.0p0"))
        self.reject(lambda d: d["gpu"]["runs"][1].update(input_sha256="wrong"))

    def test_measurement_rechecks_metal_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work/"metal").mkdir()
            shader, bridge = work/"hand.metal", work/"metal/libgrid.dylib"
            shader.write_bytes(b"shader")
            bridge.write_bytes(b"library")
            builds = {"hand": {"shader_sha256": digest(b"shader")},
                      "metal": {"dylib_sha256": digest(b"library")}}
            check_metal_files(work, builds)
            for file in (shader, bridge):
                original = file.read_bytes()
                file.write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    check_metal_files(work, builds)
                file.write_bytes(original)

    def test_cold_pipeline_cannot_be_timed(self):
        log = "metal-pipeline Apple M1\nmetal-ready\n"
        for tag in (3,4,2,5,2):
            log += f"metal-grid 4 0.0001\nmetal-domain 4 {tag}\n"
        self.assertEqual(metal_events(log,4,1)["dispatches"]["4/2"], 2)
        with self.assertRaises(ValueError):
            metal_events(log+"metal-pipeline Apple M1\n",4,1)


if __name__ == "__main__":
    unittest.main()
