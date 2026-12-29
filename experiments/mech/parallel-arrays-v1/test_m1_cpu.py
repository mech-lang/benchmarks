"""Guard the common M1 comparison against accidentally mixing tasks or baselines."""
import unittest

from m1_cpu import validate
from nbody_report import relative_speed, same_problem
from upstream import PROGRAMS


class LocalCpuTests(unittest.TestCase):
    def test_exact_initial_values_and_tolerant_simulation_results(self):
        self.assertEqual(validate([0.0, 1.0], [0.0, 1.0], 0), 0)
        for wrong in ([float("nan")], [0, 1], [1.1]):
            with self.assertRaises(ValueError):
                validate(wrong, [1.0], 3)
        with self.assertRaises(ValueError):
            validate([1.0+1e-14], [1.0], 0)
        self.assertGreater(validate([1.0+1e-14], [1.0], 3), 0)

    def test_duration_ratio_checks_both_arguments(self):
        self.assertAlmostEqual(relative_speed(35, 50), .7)
        self.assertAlmostEqual(relative_speed(50, 35), 1/.7)
        with self.assertRaises(ValueError):
            relative_speed(float('inf'), 1)

    def test_worker_count_and_references_match(self):
        ref = dict(n=1000, steps=3, workers=1, system='machine', input_sha256='a',
                   reference_output_sha256='b')
        trial = dict(ref, cells=3000, status='passed', max_abs_error=0, output_sha256='b')
        report = dict(workers=1, system='machine', reference_sha256=PROGRAMS['nbody'][1])
        self.assertTrue(same_problem(report,trial,ref))
        self.assertFalse(same_problem(dict(report, workers=4), trial, ref))
        self.assertFalse(same_problem(report, dict(trial, steps=100000), ref))
        self.assertFalse(same_problem(report, dict(trial, output_sha256='other'), ref))


if __name__ == '__main__':
    unittest.main()
