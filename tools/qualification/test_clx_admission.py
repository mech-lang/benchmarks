"""Reject incomplete or altered native observations before catalog admission."""
import copy
import unittest

from import_clx import ROOT, PACKET, read, validate_report


class Admission(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read(ROOT, PACKET / 'toolchain.json')
        cls.bounded = read(ROOT, PACKET / 'bounded-all-v2/report.json')
        cls.full = read(ROOT, PACKET / 'full-v1/report.json')
        cls.counts = read(ROOT, PACKET / 'source-counts.json')

    def check_packet(self, full=None, bounded=None):
        return validate_report(self.plan, bounded or self.bounded, full or self.full, self.counts, ROOT)

    def test_complete_packet(self):
        self.assertEqual(len(self.check_packet()), 10)

    def test_missing_observation(self):
        full = copy.deepcopy(self.full)
        full['cases'].pop()
        with self.assertRaises(AssertionError):
            self.check_packet(full=full)

    def test_altered_elapsed_time(self):
        full = copy.deepcopy(self.full)
        full['cases'][0]['elapsed_seconds'] *= 0.5
        with self.assertRaises(AssertionError):
            self.check_packet(full=full)

    def test_wrong_full_output(self):
        full = copy.deepcopy(self.full)
        next(r for r in full['cases'] if r['benchmark'] == 'mandelbrot')['stdout']['sha256'] = '0' * 64
        with self.assertRaises(AssertionError):
            self.check_packet(full=full)

    def test_changed_executable(self):
        full = copy.deepcopy(self.full)
        full['binaries']['nbody'] = '0' * 64
        with self.assertRaises(AssertionError):
            self.check_packet(full=full)

    def test_wrong_bounded_case_identity(self):
        bounded = copy.deepcopy(self.bounded)
        bounded['cases'][0]['case'] = 'unrelated'
        with self.assertRaises(AssertionError):
            self.check_packet(bounded=bounded)


if __name__ == '__main__':
    unittest.main()
