import json
import unittest

import roc_v01 as r
import roc_v01_interpreted as queue
import roc_v01_summary as summary


class RocRankingTests(unittest.TestCase):
    def test_passing_stdout_does_not_override_fasta_work_requirement(self):
        folder=r.HERE/'candidates/fasta-distribution-table'
        report=folder/'full-aot/report.json'
        self.assertEqual(json.loads(report.read_text())['status'],'PASSED')
        self.assertEqual(summary.collect(folder/'toolchain.json',report,'aot'),[])
        self.assertNotIn(folder.name,queue.ranked_queue())

    def test_loc_keeps_authored_regex_bindings_visible(self):
        folder=r.HERE/'candidates/regexredux-native-library'
        [row]=summary.collect(folder/'toolchain.json',folder/'full-interpreter/report.json','interpreter')
        self.assertEqual(row['loc'],33)
        self.assertEqual(row['authored_binding_loc'],82)
        self.assertEqual(row['application_and_binding_loc'],115)
        self.assertEqual(len(row['samples']),3)

    def test_queue_includes_minimum_loc_per_workload(self):
        pool={}
        for plan in (r.HERE/'candidates').glob('*/toolchain.json'):
            if (plan.parent/'required-work.json').is_file():
                profile=json.loads(plan.read_text())['profiles'][0]
                if profile['source_sha256'] not in r.exclusions():
                    pool[profile['name']]=profile
        for profile in json.loads((r.HERE/'toolchain.json').read_text())['profiles']:
            pool[profile['name']]=profile
        scheduled=queue.ranked_queue()
        self.assertEqual(len(scheduled),len(set(scheduled)))
        for benchmark in r.FULL:
            minimum=min(p['loc'] for p in pool.values() if p['benchmark']==benchmark)
            self.assertTrue(any(pool[k]['benchmark']==benchmark and pool[k]['loc']==minimum for k in scheduled),benchmark)


if __name__=='__main__':
    unittest.main()
