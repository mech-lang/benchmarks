"""Synthetic catalog fixtures for time-only normalization. No benchmark processes."""
import copy
import importlib.util
import json
from pathlib import Path
import statistics
import unittest

SPEC = importlib.util.spec_from_file_location('time_normalization', Path(__file__).with_name('time_normalization.py'))
time_axis = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(time_axis)


def fixture():
    data = dict(benchmarks=[], programs={}, program_inventory={}, reference_summary=[],
                formatted_reference_summary=[dict(lang='old', fast=dict(x=7, y=9))],
                history={'matched': {'seconds': 7, 'y': 0.8}})
    for name, base, challenger in [('first', 8, 4), ('second', 9, 3), ('third', 5, 6)]:
        groups = []
        data['benchmarks'].append(dict(key=name, baseline_loc=6, baseline_seconds=base, groups=groups))
        for language, median in [('old', base), ('new', challenger)]:
            keys = []
            for kind, seconds in [('fast', median), ('small', median * 2)]:
                key = f'{name}:{language}:{kind}'
                row = dict(key=key, language=language, benchmark=name, x=1.5, y=seconds / base,
                           seconds=seconds, samples=[seconds - 1, seconds, seconds + 1],
                           time_x_mech=1.25, loc=10 if kind == 'fast' else 9)
                if kind == 'fast':
                    row['publication_record'] = copy.deepcopy(row)
                keys.append(key)
                # The importer may share the selected object with inventory.
                data['programs'][key] = data['program_inventory'][key] = row
            groups.append(dict(language=language, fast=keys[0], small=keys[1], programs=keys))
    for language, measured in [('old', None), ('new', ['first', 'third'])]:
        ref = dict(lang=language)
        if measured:
            ref['measured_benchmarks'] = measured
        for kind in ('fast', 'small'):
            ys = [data['programs'][g[kind]]['y'] for b in data['benchmarks']
                  if measured is None or b['key'] in measured for g in b['groups'] if g['language'] == language]
            ref[kind] = dict(x=1.5, y=statistics.geometric_mean(ys))
        data['reference_summary'].append(ref)
    # These timed rows must move with their workload but must never set minima.
    data['program_inventory']['unused'] = dict(benchmark='first', seconds=1, y=1/8,
                                              publication_record={'seconds': 1})
    data['program_inventory']['excluded'] = dict(benchmark='second', seconds=1, y=1/9, eligible_for_chart=False)
    data['program_inventory']['pending'] = dict(benchmark='first', seconds=None, y=None)
    return data


class TimeNormalization(unittest.TestCase):
    def test_all_changed_coordinates_and_round_trip(self):
        data = fixture()
        before = copy.deepcopy(data)
        audit = json.loads(json.dumps(time_axis.apply(data)))
        self.assertEqual([b['baseline_seconds'] for b in data['benchmarks']], [4, 3, 5])
        self.assertEqual([m['winners'] for m in audit['normalizations']],
                         [['first:new:fast'], ['second:new:fast']])
        self.assertEqual(len(audit['changed_aggregate_coordinates']), 4)
        self.assertEqual(data['program_inventory']['unused']['y'], 1/4)
        self.assertEqual(data['program_inventory']['excluded']['y'], 1/3)
        self.assertNotIn('y', data['program_inventory']['unused']['publication_record'])
        self.assertIsNone(data['program_inventory']['pending']['y'])
        self.assertEqual(data['programs']['second:new:fast']['publication_record']['y'], 1)
        self.assertEqual(data['reference_summary'][0]['small']['y'], statistics.geometric_mean([4, 6, 2]))
        self.assertEqual(data['reference_summary'][1]['fast']['y'], statistics.geometric_mean([1, 6/5]))
        self.assertEqual(data['history'], before['history'])
        self.assertEqual(data['formatted_reference_summary'], before['formatted_reference_summary'])
        self.assertEqual(data['program_inventory'], {**data['program_inventory'], **data['programs']})
        current = copy.deepcopy(data)
        self.assertEqual(time_axis.historical_view(data, audit), before)
        self.assertEqual(data, current)

    def test_no_change_and_ties(self):
        data = fixture()
        first = data['benchmarks'][0]
        tied = dict(data['programs']['first:new:fast'], key='tied')
        first['groups'][1]['programs'].append('tied')
        data['programs']['tied'] = tied
        audit = time_axis.apply(data)
        self.assertEqual(audit['normalizations'][0]['winners'], ['first:new:fast', 'tied'])
        previous = copy.deepcopy(data)
        noop = time_axis.apply(data)
        self.assertFalse(noop['normalizations'])
        self.assertIs(time_axis.historical_view(data, noop), data)
        self.assertEqual(previous, data)

    def test_receipt_tampering(self):
        data = fixture()
        audit = time_axis.apply(data)
        for change in [
            lambda a: a['normalizations'][0]['changed_program_coordinates'].pop(),
            lambda a: a['normalizations'][1]['winners'].clear(),
            lambda a: a['normalizations'][0].update(after=1),
            lambda a: a['normalizations'][1].update(before=0),
            lambda a: a['changed_aggregate_coordinates'].pop(),
            lambda a: a['changed_aggregate_coordinates'][0].update(kind='x'),
            lambda a: a['normalizations'][0]['changed_program_coordinates'][0].update(pool='history'),
        ]:
            wrong = copy.deepcopy(audit)
            change(wrong)
            with self.assertRaises(ValueError):
                time_axis.historical_view(data, wrong)

    def test_invalid_input_fails_before_mutation(self):
        for corrupt in [
            lambda d: d['programs']['first:new:fast'].update(seconds=0),
            lambda d: d['programs']['first:new:fast'].update(seconds=-1),
            lambda d: d['programs']['first:new:fast'].update(seconds=float('inf')),
            lambda d: d['programs']['first:new:fast'].update(seconds=True),
            lambda d: d['programs']['first:new:fast'].update(seconds=None),
            lambda d: d['programs'].pop('second:new:small'),
            lambda d: d['benchmarks'][1]['groups'][0].update(fast='second:old:small'),
            lambda d: d['reference_summary'][0].update(measured_benchmarks=['nonsense']),
            lambda d: d['reference_summary'][1]['small'].update(y=0),
            lambda d: d['programs']['third:new:fast']['publication_record'].update(y=10),
        ]:
            data = fixture()
            corrupt(data)
            before = copy.deepcopy(data)
            with self.assertRaises(ValueError):
                time_axis.apply(data)
            self.assertEqual(data, before)

    def test_current_view_tampering(self):
        for corrupt in [
            lambda d: d['benchmarks'][0].update(baseline_seconds=8),
            lambda d: d['program_inventory']['excluded'].update(y=0.125),
            lambda d: d['programs']['first:new:fast']['publication_record'].update(y=0.5),
            lambda d: d['reference_summary'][0]['fast'].update(y=2),
            lambda d: d['programs']['second:new:fast'].update(seconds=2),
        ]:
            data = fixture()
            audit = time_axis.apply(data)
            corrupt(data)
            with self.assertRaises(ValueError):
                time_axis.historical_view(data, audit)


if __name__ == '__main__':
    unittest.main()
