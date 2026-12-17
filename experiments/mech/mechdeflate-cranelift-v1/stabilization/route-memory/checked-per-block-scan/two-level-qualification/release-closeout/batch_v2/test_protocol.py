"""Exercise the actual parser, not just the outer file digest. Requires one real smoke leg."""
from copy import deepcopy
import gzip
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

from support import read, write
from references import HIST  # Register the pinned statistics module.
from campaign_stats import balanced_cycles
from campaigns import observation
from .protocol import ACTORS
from .verify import replay


class Mutations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.case = Path(tmp.name)/'case'
        shutil.copytree(SOURCE,self.case)
        self.spec = read(self.case/'spec.json')
        self.trace = self.case/'raw.tsv.gz'
        self.lines = gzip.decompress(self.trace.read_bytes()).decode().splitlines()
        self.original = self.check()
        self.assertEqual(len(self.original),48)

    def check(self):
        return replay(self.case,self.spec,ACTORS,INDEX,balanced_cycles)

    def reject(self,lines):
        self.trace.write_bytes(gzip.compress(('\n'.join(lines)+'\n').encode()))
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_and_extra(self):
        for j in (0,4,5,12,203,204,211):
            self.reject(self.lines[:j]+self.lines[j+1:])
        self.reject(self.lines+[self.lines[-1]])

    def test_startup_and_sequence(self):
        for i in (0,1,2,3):
            changed = self.lines.copy()
            changed[i] = changed[i].replace('125 3','125 4')
            self.reject(changed)
        for i in (4,12,14,16,150,204):
            changed = self.lines.copy()
            changed[i],changed[i+1] = changed[i+1],changed[i]
            self.reject(changed)

    def test_data(self):
        # worker role, command, index, ticks, calls, compressed hash, wall, length
        for i in (4,5,12,13,14,15,203,204):
            for field,value in [(0,'unknown'),(1,'Z'),(2,'888'),(3,'0'),(3,'-1'),
                                (3,'1.2'),(3,'1e3'),(3,'NaN'),(3,'18446744073709551616'),
                                (4,'513'),(5,'0'*64),(6,'1'),(7,'-1')]:
                with self.subTest(row=i,field=field,value=value):
                    lines = self.lines.copy()
                    words = lines[i].split(' ')
                    words[field] = (words[0].split('\t')[0]+'\t' if field==0 else '')+value
                    lines[i] = ' '.join(words)
                    self.reject(lines)

    def test_zero_under_positive_warmup(self):
        lines = self.lines.copy()
        words = lines[4].split(' ')
        words[9] = str(int(words[9])+int(words[8]))
        words[8] = '0'
        lines[4] = ' '.join(words)
        self.reject(lines)

    def test_worker_hash(self):
        wrong = deepcopy(self.spec)
        wrong['workers'][ACTORS[0]]['binary'] = wrong['workers'][ACTORS[1]]['binary']
        write(self.case/'spec.json',wrong)
        with self.assertRaises(ValueError):
            self.check()

    def test_legacy_zero(self):
        case = dict(name='control',raw_bytes=5,capacity=5,input_bytes=0,prefix_bytes=0)
        sample = {k:v for k,v in case.items() if k!='name'}
        sample.update(case='control',sample=1,seconds=0,warmup=False,profile=False,
                      independent_inflation=True, input_alias_unchanged=True,
                      borrowed_output_alias_unchanged=True,exact_reference=True)
        invalid = {}
        observation(sample,'roc',case,{},1,'mech-experiment',invalid)
        self.assertEqual(invalid,{'control/roc':{'count':1,'first_sample':1}})


if __name__ == '__main__':
    SOURCE = Path(sys.argv.pop(1))
    INDEX = int(sys.argv.pop(1))
    unittest.main(verbosity=2)
