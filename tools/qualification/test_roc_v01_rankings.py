import json
import unittest
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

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

    def test_length_endpoints_include_the_cost_of_local_bindings(self):
        def row(name, loc, bindings, seconds, mode):
            return dict(name=name,source=name+'.roc',plan=name+'/toolchain.json',loc=loc,
                        authored_binding_loc=bindings,application_and_binding_loc=loc+bindings,
                        seconds=seconds,mode=mode,report=name+'/report.json')
        native=row('native',33,82,1.0,'interpreter')
        pure=row('pure',34,0,2.0,'aot')
        attempt={**pure,'stages':{'full-interpreter':'FAILED'}}
        candidates=[native,pure,attempt]
        self.assertEqual(summary.shortest_source(candidates,'loc')['name'],'native')
        shortest=summary.shortest_source(candidates,'application_and_binding_loc')
        self.assertEqual(shortest['name'],'pure')
        self.assertNotIn('interpreter_seconds',shortest)
        self.assertEqual(shortest['failed_interpreter_report'],'pure/full-interpreter/report.json')
        measured=[native,{**pure,'mode':'interpreter'}]
        self.assertEqual([r['name'] for r in summary.pareto_frontier(measured,'loc')],['native'])
        self.assertEqual([r['name'] for r in summary.pareto_frontier(measured,'application_and_binding_loc')],['pure','native'])

    def test_ratio_requires_the_same_stdin_as_the_archived_mech_runs(self):
        n,size,output_sha=r.FULL['revcomp']
        peer=dict(key='program',benchmark='revcomp',samples=[1,2,3],seconds=2,files=['source'])
        stdin=dict(bytes=100,sha256='expected')
        receipt=dict(programs={'program':dict(benchmark='revcomp',source_sha256='source',
            phase='fresh-full-process',command=['mech','source','resident'],samples_seconds=[1,2,3],
            median_seconds=2,sample_validation=[dict(reference_match=True)]*3,
            expected_output=dict(bytes=size,sha256=output_sha),stdin=stdin)})
        candidate=dict(workload_size=n,stdin=dict(bytes=100,sha256='different'))
        with self.assertRaisesRegex(AssertionError,'Input differs'):
            summary.interpreter_peer(peer,receipt,[candidate])
        candidate['stdin']=stdin
        self.assertEqual(summary.interpreter_peer(peer,receipt,[candidate])['seconds'],2)

    def test_full_queue_keeps_tradeoffs_and_overlapping_speed_samples(self):
        samples=dict(fast=[1,1.1,1.2],tiny=[2.4,2.5,2.6],middle=[1.5,1.6,1.7],
                     stock=[1.8,1.9,2],overlap=[1.19,1.3,1.35],dominated=[2.8,2.9,3])
        loc=dict(fast=100,tiny=15,middle=40,stock=50,overlap=130,dominated=120)
        combined={**loc,'tiny':135,'middle':140}
        self.assertEqual(set(queue.screen_challengers(samples,loc,combined)),
                         {'fast','tiny','middle','stock','overlap'})

    def test_measure_pins_inputs_under_the_same_lease_as_the_full_runs(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)/'example'
            folder.mkdir()
            plan=folder/'toolchain.json'
            plan.write_text('{}')
            lease=object()
            with (patch.object(queue,'idle_runner',return_value=nullcontext(lease)),
                  patch.object(queue,'report',return_value={}),
                  patch.object(queue,'completed',side_effect=[False,False,True]),
                  patch.object(queue,'layout',return_value=(plan,folder,folder/'full-interpreter')),
                  patch.object(r,'run') as run):
                self.assertTrue(queue.measure(folder))
                run.assert_called_once()
                self.assertIs(run.call_args.kwargs['lease'],lease)
                self.assertEqual(run.call_args.args[0].modes,['interpreter'])
                self.assertEqual(run.call_args.args[0].samples,3)


if __name__=='__main__':
    unittest.main()
