"""Regression controls for the independent tally after strict replay."""
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from support import write
from .clock import tally


class ClockTally(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.case = self.root/'demo'
        self.case.mkdir()
        roles = {'left':'F','right':'archive','roc':'roc','peer':'libdeflate'}
        write(self.case/'spec.json',dict(workers={slot:dict(role=role) for slot,role in roles.items()},count=64))
        self.lines = []
        for slot,role in roles.items():
            self.lines.extend(f'{slot}\t{role} B {i} 123 64 digest 456 1\n' for i in range(1,51))
            self.lines.append(f'{slot}\treleased\n')

    def count(self):
        with gzip.open(self.case/'raw.tsv.gz','xt') as sink:
            sink.writelines(self.lines)
        return tally(self.root,'demo','session','forward','A')

    def test_acknowledged(self):
        groups = self.count()
        self.assertEqual(len(groups),4)
        self.assertEqual(sum(r['calls'] for r in groups),4*48*64)

    def test_wrong_acknowledgement(self):
        self.lines[-1] = 'peer\tfailed\n'
        with self.assertRaises(ValueError):
            self.count()

    def test_bad_slot(self):
        self.lines[1] = self.lines[1].replace('left', 'right')
        with self.assertRaises(ValueError):
            self.count()

    def test_zero_duration(self):
        self.lines[1] = self.lines[1].replace(' 123 ', ' 0 ')
        with self.assertRaises(ValueError):
            self.count()


if __name__ == '__main__':
    unittest.main()
