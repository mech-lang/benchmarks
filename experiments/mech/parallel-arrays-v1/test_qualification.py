import io
import struct
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from local import score
from portability import datasets
from qualify import check_uniform_attention, fingerprint, unpack
from scorecard import measurements, totals, vs_futhark


class QualificationTests(unittest.TestCase):
    def test_published_ratios_use_same_target_and_invert_runtime(self):
        rows = datasets(appendix=True)
        circle = next(r for r in rows if r["dataset"] == "circle")
        self.assertFalse(circle["baseline_gpu"])
        self.assertEqual(vs_futhark(circle, "accelerate", "gpu"), Decimal("0.06") / Decimal("0.65"))
        self.assertEqual(vs_futhark(circle, "futhark", "gpu"), 1)
        self.assertIsNone(vs_futhark(circle, "dace", "gpu"))
        large = next(r for r in rows if r["dataset"] == "100k")
        self.assertEqual(vs_futhark(large, "sac", "cpu"),
                         Decimal(large["sac_cpu"]) / Decimal(large["futhark_cpu"]))

    def test_missing_is_unscored_and_never_a_measured_zero(self):
        rows = datasets(appendix=True)
        for lang, counts in {
                "mech": (0, 0, 0, 0), "accelerate": (10, 0, 0, 0),
                "dace": (3, 0, 0, 0), "futhark": (10, 2, 1, 1),
                "apl": (0, 0, 0, 0), "sac": (3, 0, 0, 0)}.items():
            cells = list(measurements(rows, lang))
            self.assertEqual(totals(cells, "single_source"), counts)
            self.assertEqual(sum(c["disposition"] == "no GPU baseline" for c in cells), 3)
        self.assertEqual(totals(list(measurements(rows, "dace")), "including_separate"),
                         (10, 4, 1, 1))
        self.assertTrue(all(c["single_source"] is None for c in measurements(rows, "mech")))

    def test_mech_uses_same_thresholds_and_both_targets(self):
        base = dict(datasets()[0], baseline_cpu="10", baseline_gpu="20", mech_cpu="8")
        missing = next(measurements([base], "mech"))
        self.assertIsNone(missing["single_source"])
        self.assertEqual(missing["cpu"], Decimal(".8"))
        paired = list(measurements([dict(base, mech_gpu="25")], "mech"))
        self.assertEqual(totals(paired, "single_source"), (1, 1, 0, 0))
        self.assertEqual(paired[0]["single_source"], Decimal(".8"))
        with self.assertRaises(ValueError):
            list(measurements([base, base], "mech"))

    def test_local_speed_is_inverse_time_and_requires_correctness(self):
        bad = dict(status="failed", error="unsupported")
        self.assertNotIn("mech_relative_speed", score(bad, [0.002, 0.003]))
        data = dict(status="passed", samples_seconds=[0.01, 0.03], mean_seconds=0.02)
        self.assertAlmostEqual(score(data.copy(), [0.005, 0.015])["mech_relative_speed"], 0.5)
        for times in [[0.001], [0, 0.001], [float("nan"), 0.001]]:
            with self.assertRaises(ValueError):
                score(data.copy(), times)

    def test_binary_arrays_checked_including_precision_and_delimiters(self):
        payload = struct.pack("<4f", 1, 1, 1, 1)
        raw = b"b\x02\x02 f32" + struct.pack("<qq", 2, 2) + payload + b"\n"
        with tempfile.TemporaryDirectory() as name:
            def read(data, target):
                return unpack(io.BytesIO(data), Path(name)/target, "f32", [2, 2], [2, 2])
            for truncated in (raw[:-1], raw[:-4], raw.replace(b"f32", b"f64")):
                with self.assertRaises(ValueError):
                    read(truncated, "x")
            a, b = read(raw, "a"), read(raw, "b")
            self.assertEqual(fingerprint({"Q": a}), fingerprint({"Q": b}))
            data = dict(Q=a, K=b, V=a)
            out = dict(mode="verified-warm", element="f32", values=[1.0]*4, shape=[2, 2])
            check_uniform_attention(data, out)
            with self.assertRaises(ValueError):
                check_uniform_attention(data, dict(out, values=[1.0, 1.0, 1.0, 0.0]))
            Path(b["file"]).write_bytes(bytes(len(payload)))
            self.assertNotEqual(fingerprint({"Q": a}), fingerprint({"Q": b}))
            with self.assertRaises(ValueError):
                check_uniform_attention(data, out)


if __name__ == "__main__":
    unittest.main()
