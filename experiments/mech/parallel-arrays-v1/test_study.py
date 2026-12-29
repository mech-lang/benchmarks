import math
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from cases import smoke_cases
from portability import coverage, datasets, per_target, score
from run import check, measure


class PortabilityTests(unittest.TestCase):
    def test_paired_comparisons(self):
        rows = datasets()
        self.assertTrue(all(len(r) == 24 and None not in r.values() for r in rows))
        self.assertEqual(len(rows), 13)
        self.assertEqual([int(r["n"])**2 * int(r["steps"]) for r in rows if r["workload"] == "nbody"],
                         [100_000_000_000] * 3)
        scores = coverage(rows)
        self.assertEqual(len(scores), 10)
        self.assertFalse(any(key[0] == "quickhull" for key in scores))
        self.assertEqual([(key, lang) for key, ratios in scores.items()
                          for lang, ratio in ratios.items() if ratio >= Decimal("0.8")],
                         [(("nbody", "10k"), "futhark"), (("nbody", "100k"), "futhark")])
        self.assertEqual(sum(max(r.values()) >= 1 for r in scores.values()), 1)
        extra = coverage(rows, allow_separate=True)
        self.assertEqual(sum(max(r.values()) >= Decimal("0.8") for r in extra.values()), 4)

    def test_threshold_sensitivity_to_printed_precision(self):
        for appendix, ties_or_better in ((False, 23), (True, 21)):
            rows = datasets(appendix)
            best = list(per_target(rows))
            self.assertEqual(len(best), 36)
            self.assertEqual(sum(s >= 1 for s in best), ties_or_better)
            self.assertEqual(sum(s > Decimal("0.8") for s in best), 27)
            self.assertEqual(sum(s < Decimal("0.5") for s in best), 2)
        for allow in (False, True):
            def passes(rows):
                return {(key, lang, t) for key, pairs in coverage(rows, allow_separate=allow).items()
                        for lang, value in pairs.items() for t in [Decimal("0.8"), 1] if value >= t}
            self.assertEqual(passes(datasets()), passes(datasets(appendix=True)))

    def test_never_mix_languages_or_impute_missing_results(self):
        row = dict(datasets()[0], baseline_cpu="10", baseline_gpu="10", futhark_cpu="9",
                   futhark_gpu="2", accelerate_cpu="1", accelerate_gpu="11",
                   sac_gpu="", apl_cpu="", dace_gpu="17", dace_cpu="11")
        pairs = next(iter(coverage([row]).values()))
        self.assertEqual(max(pairs.values()), Decimal("0.2"))
        self.assertIsNone(score(row, "sac"))
        self.assertNotIn("dace", pairs)
        self.assertEqual(score(dict(row, futhark_gpu="8"), "futhark"), Decimal("0.8"))
        self.assertEqual(score(dict(row, unit="s", futhark_gpu="20"), "futhark"), Decimal("0.5"))
        with self.assertRaises(ValueError):
            coverage([row, row])


class ExecutionTests(unittest.TestCase):
    def test_previous_velocity_and_signed_source_mass(self):
        zero, one, two, near, signed, *_ = smoke_cases()
        self.assertEqual(zero.expected, one.expected)
        self.assertAlmostEqual(two.expected[0], 0.01999999997, places=14)
        self.assertAlmostEqual(two.expected[3], 0.970000000045, places=14)
        self.assertAlmostEqual(near.expected[0], 0.0003125, places=15)
        self.assertTrue(any(m < 0 for m in signed.inputs["M"]["values"]))

    def test_reject_bad_results_and_timing(self):
        case = next(smoke_cases())
        mode = "verified-warm"
        valid = dict(status="ok", mode=mode, values=case.expected, shape=[2, 3], element="f64",
                     samples_seconds=[1e-4])
        self.assertEqual(check(case, valid, 1, mode), 0)
        for change in [dict(status="error"), dict(mode="resident-reference-only"),
                       dict(values=[]), dict(shape=[3, 2]), dict(element="f32"), dict(samples_seconds=[]),
                       dict(samples_seconds=[0]), dict(samples_seconds=[float("nan")])]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(case, valid | change, 1, mode)
        for bad in (2.0, float("inf"), float("nan"), "NaN", False):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check(case, dict(valid, values=case.expected[:-1] + [bad]), 1, mode)
        with self.assertRaises(ValueError):
            check(case, dict(valid, values=case.expected[:-1] + [math.ulp(0.0)]), 1, mode)

    def test_attention_precision_is_selected_by_source(self):
        case = next(c for c in smoke_cases() if c.name == "mixed")
        mode = "resident-check"
        valid = dict(status="ok", mode=mode, element="f32", shape=[3, 2],
                     values=[v + 1e-7 for v in case.expected])
        check(case, valid, 0, mode, "attention-f32")
        with self.assertRaises(ValueError):
            check(case, valid, 0, mode, "attention")
        with self.assertRaises(ValueError):
            check(case, dict(valid, element="f64"), 0, mode, "attention")

    def test_failed_execution_never_runs_large_reference_or_keeps_timing(self):
        case = next(smoke_cases())
        result = dict(status="error", error="limit reached", samples_seconds=[0.1])
        with patch("run.invoke", return_value=(result, 1234)), patch("run.nbody_result") as ref:
            row = measure(Path("driver"), case, 1, False, 30, reference=Path("reference"))
        ref.assert_not_called()
        self.assertEqual(row["status"], "failed")
        self.assertEqual(row["error"], "limit reached")
        self.assertNotIn("samples_seconds", row)

    def test_paired_paths_use_identical_source_and_input(self):
        case = list(smoke_cases())[2]
        result = dict(status="ok", element="f64", values=case.expected, shape=[2, 3])
        warm = dict(result, mode="verified-warm", samples_seconds=[0.01, 0.03])
        resident = dict(result, mode="resident-check")
        with patch("run.invoke", side_effect=[(warm, 100), (resident, 105)]):
            a = measure(Path("driver"), case, 2, False, 30)
            b = measure(Path("driver"), case, 0, True, 30)
        for key in ("source_sha256", "input_sha256", "output_sha256"):
            self.assertEqual(a[key], b[key])
        self.assertEqual(a["interactions"], 8)
        self.assertAlmostEqual(a["nominal_gflops"], 1e-5)
        self.assertNotIn("mean_seconds", b)


if __name__ == "__main__":
    unittest.main()
