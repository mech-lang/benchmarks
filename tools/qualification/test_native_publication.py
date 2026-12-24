"""Recompute native endpoints and exercise rejection paths without timing any executable."""
import copy
import statistics
import unittest
from datetime import datetime
from unittest.mock import patch

import import_mech_aot as mech
from qualification import blood_evidence as blood
from qualification.mech_aot_build import COMPACT, SHORT, VERSIONS, source_path

ROOT, BASE = mech.ROOT, mech.BASE


class NativePublication(unittest.TestCase):
    def test_process_boundaries_and_outputs(self):
        intervals = []
        for folder, names in [(BASE, mech.FULL), (BASE/'compact', COMPACT), (BASE/'short', SHORT)]:
            _, doc, groups = mech.check_cohort(ROOT, folder, names)
            self.assertEqual(sum(map(len,groups.values())),8*len(names))
            intervals.extend(doc['runs'])
        results = blood.validate_report(ROOT,True,m3=True)
        self.assertEqual(sum(len(p['samples']) for p in results.values()),165)
        intervals.extend(mech.load(ROOT/blood.M3/'full.json')['cases'])
        self.assertEqual(len(intervals), 333)
        intervals.sort(key=lambda r:r['started_utc'])
        for left,right in zip(intervals,intervals[1:]):
            self.assertLessEqual(datetime.fromisoformat(left['finished_utc']), datetime.fromisoformat(right['started_utc']))

    def test_separate_release_keeps_catalogue_pins(self):
        stamp = '20261224-01'
        folder = BASE.parent / stamp
        revision = VERSIONS[stamp][0]
        build, runs, groups = mech.check_cohort(ROOT, folder, mech.FULL, revision=revision, trials=12)
        self.assertFalse(runs['chart_admission'])
        self.assertEqual(len(runs['bounded']), 149)
        for b in mech.FULL:
            self.assertEqual(len(groups[b]), 12)
            self.assertEqual(mech.sha(source_path(stamp, b)), build['programs'][b]['source_sha256'])
        with self.assertRaisesRegex(ValueError, 'wrong compiler'):
            mech.check_cohort(ROOT, folder, mech.FULL)
        with self.assertRaisesRegex(ValueError, 'measurement plan'):
            mech.check_cohort(ROOT, folder, mech.FULL, revision=revision)
        with self.assertRaisesRegex(ValueError, 'wrong compiler'):
            mech.check_cohort(ROOT, BASE, mech.FULL, revision=revision, trials=12)

    def test_fasta_recipe(self):
        for folder in (BASE, BASE/'compact', BASE/'short'):
            recipe = mech.load(ROOT/folder/'build.json')['programs']['fasta']
            mech.check_recipe('fasta', recipe)
            for value in ({}, {'MECH_CONTROL_EXACT_FLOAT_COMPARE':'1'}):
                with self.assertRaisesRegex(ValueError, 'MECH_CONTROL_EXACT_FLOAT_COMPARE'):
                    mech.check_recipe('fasta', dict(recipe, environment=value))
            for field in ('divisions','comparisons'):
                counts = dict(recipe['floating_work'])
                counts[field] = 0
                with self.assertRaisesRegex(ValueError, 'floating'):
                    mech.check_recipe('fasta', dict(recipe, floating_work=counts))

    def test_target_cpu(self):
        plan = mech.load(ROOT/blood.M3/'toolchain.json')
        sizes = mech.load(ROOT/blood.M3/'source-counts.json')
        for key, value in [('build_environment',{}), ('build_environment',{'BLOOD_CPU':'apple-m1'}),
                           ('target_cpu_evidence',{}), ('target_cpu_evidence',{'target_cpu':'apple-m3','object_receipts':[]})]:
            doc = copy.deepcopy(plan)
            doc['profiles']['fast-fasta'][key] = value
            with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, 'fast-fasta missing (M3|object receipts)'):
                blood.check_toolchain(ROOT,doc,sizes,m3=True)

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

    def test_release_adds_twelve_fresh_samples_to_each_workload(self):
        catalog = mech.load(ROOT/'data/benchmarks.json')
        recipes = mech.load(ROOT/'data/reproducibility.json')['programs']
        releases = [mech.load(ROOT/r.folder/'admission.json') for r in mech.RELEASES]
        release = mech.RELEASES[-1]
        previous, current = releases[-2:]
        self.assertEqual(current['full_samples'], 120)
        self.assertEqual(len(current['programs']), 10)
        for key in current['programs']:
            program = catalog['programs'][key]
            name = program['benchmark']
            self.assertEqual(current['choices'][name]['before'], previous['choices'][name]['after'])
            self.assertEqual(program['compiler_revision'], release.revision)
            self.assertEqual(program['report'], str(release.report(program['variant'],name)))
            raw = mech.load(ROOT/program['report'])['runs']
            expected = [r for r in raw if r['benchmark']==name and r.get('version','refined')=='refined']
            self.assertEqual(expected,recipes[key]['samples'])
            self.assertEqual(program['files'], [mech.sha(ROOT/program['file_roles'][program['files'][0]]['source_path'])])
            self.assertTrue(all(r['binary_sha256']==program['binary_sha256'] for r in expected))
            if name in release.refinements:
                self.assertEqual(program['source_report'], str(release.folder/'refined/plan.json'))
                self.assertEqual(len(raw),108)
                self.assertTrue(all(r['version']=='refined' for r in expected))
                self.assertIn(program['source_report'],[item['path'] for item in recipes[key]['evidence']])
            self.assertEqual(recipes[key]['source_revision'], release.source_revision)
            self.assertEqual(recipes[key]['compiler_identity']['revision'], release.revision)
            self.assertEqual(program['samples'], [s['elapsed_seconds'] for s in recipes[key]['samples']])
            self.assertEqual(len(program['samples']), release.trials)
            self.assertEqual(program['seconds'], statistics.median(program['samples']))
            self.assertIn('/blob/' + release.source_revision + '/', program['source_url'])
            prior_key = previous['choices'][name]['after']['fast']
            self.assertNotEqual(recipes[prior_key]['compiler_identity']['revision'], release.revision)

    def test_refinements_reject_missing_samples_and_mismatched_builds(self):
        release = mech.RELEASES[-1]
        report = release.folder/'refined/observations.json'
        original = mech.load
        for field, value in [('version','first'), ('binary_sha256','bad'), ('stdout',{'bytes':0,'sha256':'bad'}),
                             ('trial',999), ('elapsed_seconds',0), ('exit_code',1)]:
            def tamper(path):
                doc = original(path)
                if path == ROOT/report:
                    next(r for r in doc['runs'] if r['version']=='refined')[field] = value
                return doc
            with self.subTest(field=field), patch.object(mech,'load',tamper), self.assertRaises(ValueError):
                mech.load_measurements(ROOT,report)

    def test_native_endpoints(self):
        catalog = mech.load(ROOT/'data/benchmarks.json')
        receipt = mech.load(ROOT/mech.RELEASES[-1].folder/'admission.json')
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
                    old = receipt['choices'][b['key']]['before']
                    for kind,axes in [('fast',('seconds','loc')), ('small',('loc','seconds'))]:
                        self.assertLessEqual(tuple(pool[g[kind]][axis] for axis in axes),
                                             tuple(pool[old[kind]][axis] for axis in axes))


if __name__=='__main__':
    unittest.main()
