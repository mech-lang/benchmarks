from fractions import Fraction
from statistics import median
import unittest

from paired_rounds import paired


class PairedTest(unittest.TestCase):
    def test_change_of_speed_between_roles(self):
        # Different transition rounds can reverse a decision based on separate medians.
        a = [53] * 6 + [17] * 6
        b = [36] * 7 + [14] * 5
        self.assertLess(median(a), median(b))
        result = paired(list(zip(a, b)))
        self.assertFalse(result["paired_pass"])
        self.assertEqual(result["mech_faster"], 1)
        self.assertEqual(result["c_faster"], 11)

    def test_even_sample_uses_signed_difference(self):
        # Both orders give a ratio median of 1.25 even though
        # the paired wall differences are equal in magnitude and opposite in sign.
        times = [(1, 2), (2, 1)]
        for data in (times, [(b, a) for a, b in times]):
            self.assertTrue(paired(data)["paired_pass"])
            self.assertEqual(paired(data)["median_delta_ns"], 0)

    def test_reversing_peers_reverses_sign(self):
        times = [(Fraction(9, 2), 2), (7, 6), (1, 2), (8, 8)]
        left = paired(times)
        right = paired([(b, a) for a, b in times])
        self.assertEqual(left["median_delta_ns"], -right["median_delta_ns"])
        self.assertNotEqual(left["paired_pass"], right["paired_pass"])
        self.assertEqual(left["ties"], 1)
        self.assertEqual(left["c_faster"], right["mech_faster"])

    def test_incomplete_or_nonpositive(self):
        for times in [[], [(1, 0)], [(0, 2)], [(3, -1)]]:
            with self.assertRaises(ValueError):
                paired(times)


if __name__ == "__main__":
    unittest.main()
