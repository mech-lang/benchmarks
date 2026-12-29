"""Recheck the recorded direct Metal comparisons without requiring an Apple GPU."""
import json
import math
import struct
import unittest

from m1_gpu import ARCHIVE, ROOT, SOURCE, STUDY, TOLERANCE, check, file_digest, summary

RESULTS = ROOT / "results/apple-m1-metal"


class MetalResults(unittest.TestCase):
    def test_reference_and_timings(self):
        archive = json.loads(ARCHIVE.read_text())
        study = json.loads(STUDY.read_text())
        self.assertEqual(file_digest(SOURCE), study["mech_source_sha256"])
        binaries, plans = set(), {}
        for mode in ("uniform", "mixed"):
            report = json.loads((RESULTS / f"attention-full-{mode}.json").read_text())
            self.assertEqual(report["inputs"], mode)
            self.assertEqual(report["source_sha256"], file_digest(SOURCE))
            self.assertEqual(report["cpu_archive_sha256"], file_digest(ARCHIVE))
            binaries.add((report["driver_sha256"], report["runner_sha256"]))
            samples = report["samples"]
            self.assertGreaterEqual(samples, 10)
            self.assertEqual(len(report["runs"]), 4)
            for row, cpu in zip(report["runs"], archive["runs"], strict=True):
                dims = (row["n"], row["d"])
                self.assertEqual(dims, (cpu["n"], cpu["d"]))
                self.assertEqual(row["status"], "passed")
                self.assertEqual(row["input_sha256"], cpu[mode]["input_sha256"])
                self.assertEqual(row["output_sha256"]["cpu"], cpu[mode]["output_sha256"]["current"])
                self.assertEqual(row["runner"]["device"], "Apple M1")
                self.assertEqual(row["plan"]["schedule"]["kind"], "stream")
                self.assertEqual(len(row["plan"]["schedule"]["kernels"]), 1)
                # Same shapes must compile to identical plans for unrelated data.
                key = row["plan_sha256"], row["shader_sha256"]
                self.assertEqual(plans.setdefault(dims, key), key)
                errors = row["max_abs_error"]
                self.assertEqual(set(errors), {"cpu_mech", "cpu_native", "mech_native"})
                for error in errors.values():
                    self.assertTrue(0 <= error <= TOLERANCE)
                if mode == "uniform":
                    self.assertEqual(len(set(row["output_sha256"].values())), 1)
                for prefix, timings in (("", row["runner"]), ("gpu_", row["runner"]["gpu_seconds"])):
                    stats = {k: summary(timings[k], samples) for k in ("mech", "native")}
                    self.assertEqual(stats, row[prefix + "stats"])
                    ratio = stats["native"]["mean_seconds"] / stats["mech"]["mean_seconds"]
                    self.assertEqual(row["relative_" + prefix + "time"], {"mech": 1.0, "native": ratio})
                    self.assertTrue(all(t["relative_se"] < .03 for t in stats.values()))
        self.assertEqual(len(binaries), 1)

    def test_reject_bad_data(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.assertRaises(ValueError):
                check(dict(cpu=bytes(4), mech=struct.pack("<f", bad), native=bytes(4)), 1)
        for times in ([0, 1], [1], [-1, 2], [1, math.nan]):
            with self.assertRaises(ValueError):
                summary(times, 2)


if __name__ == "__main__":
    unittest.main()
