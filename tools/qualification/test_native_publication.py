"""Recompute native endpoints and exercise rejection paths without timing any executable."""
import statistics
import unittest
from datetime import datetime
from unittest.mock import patch

import import_mech_aot as mech
from qualification import blood_evidence as blood
from qualification.mech_aot_build import COMPACT, SHORT

ROOT, BASE = mech.ROOT, mech.BASE


class NativePublication(unittest.TestCase):
    def test_process_boundaries_and_outputs(self):
        intervals = []
        for folder, names in [(BASE, mech.FULL), (BASE/'compact', COMPACT), (BASE/'short', SHORT)]:
            _, doc, groups = mech.check_cohort(ROOT, folder, names)
            self.assertEqual(sum(map(len,groups.values())),8*len(names))
            intervals.extend(doc['runs'])
        results = blood.validate_report(ROOT,True)
        self.assertEqual(sum(len(p['samples']) for p in results.values()),125)
        intervals.extend(mech.load(ROOT/blood.SERIES)['runs'])
        intervals.extend(mech.load(ROOT/blood.PACKET/'native-v1/ranked/full.json')['cases'])
        intervals.sort(key=lambda r:r['started_utc'])
        for left,right in zip(intervals,intervals[1:]):
            self.assertLessEqual(datetime.fromisoformat(left['finished_utc']), datetime.fromisoformat(right['started_utc']))

    def test_tampered_records(self):
        original = mech.load
        for field, value in [('trial',2),('source_sha256','bad'),('elapsed_seconds',0),('exit_code',1),
                             ('stdout',{}),('binary_sha256','bad'),('command',[])]:
            def tamper(path):
                doc = original(path)
                if path.name=='runs.json':
                    doc['runs'][0][field] = value
                return doc
            with self.subTest(field=field), patch.object(mech,'load',tamper), self.assertRaises(ValueError):
                mech.check_cohort(ROOT,BASE,mech.FULL)

    def test_native_endpoints(self):
        catalog = mech.load(ROOT/'data/benchmarks.json')
        receipt = mech.load(ROOT/BASE/'admission.json')
        pool = catalog['programs']
        for b in catalog['benchmarks']:
            for g in b['groups']:
                if g['language'] not in ('mech','blood'):
                    continue
                candidates = [pool[key] for key in g['programs'] if pool[key].get('eligible_for_chart',True)]
                for row in candidates:
                    self.assertEqual(row['seconds'],statistics.median(row['samples']))
                    self.assertEqual(row['y'],row['seconds']/b['baseline_seconds'])
                self.assertEqual(g['fast'],min(candidates,key=lambda r:(r['seconds'],r['loc']))['key'])
                self.assertEqual(g['small'],min(candidates,key=lambda r:(r['loc'],r['seconds']))['key'])
                if g['language']=='mech':
                    for kind,old in receipt['choices'][b['key']]['before'].items():
                        self.assertLessEqual(pool[g[kind]]['seconds'],pool[old]['seconds'])


if __name__=='__main__':
    unittest.main()
