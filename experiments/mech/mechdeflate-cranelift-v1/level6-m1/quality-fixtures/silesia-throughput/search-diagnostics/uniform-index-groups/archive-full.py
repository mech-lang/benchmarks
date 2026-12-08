"""Record every fixture and Silesia timing for grouped history updates in the checked parser."""

import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from statistics import mean


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    latest = json.loads((stage / 'starting-qualification.json').read_text())
    out = lab.parent / ('benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/'
                         'quality-fixtures/silesia-throughput/search-diagnostics/uniform-index-groups')
    checks = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))
    fixture = checks['observations'](stage / 'outlined-full-fixtures')
    silesia = {name: json.loads((stage / 'outlined-full-silesia' / f'{name}.json').read_text())
               for name in ('forward', 'reverse', 'verified', 'pins')}
    exact = json.loads((stage / 'verified-uniform-seven-outlined.json').read_text())
    workers = exact['worker_sha256']
    for data, control, size, cycles in ((fixture, 'incumbent', 81, 3), (silesia, 'parity', 12, 1)):
        assert len(data['verified']) == size and data['pins']['cycles'] == cycles
        assert data['pins']['actor_sha256'] == {
            'candidate': workers['uniform-seven-outlined'], 'libdeflate': workers['libdeflate'],
            control: workers['incumbent'],
        }
        for direction in ('forward', 'reverse'):
            assert data[direction].keys() == data['verified'].keys()
            assert all(len(row['blocks']) == cycles * 6 for row in data[direction].values())
        for case, streams in data['verified'].items():
            assert streams['candidate'] == streams[control]
            expected = exact['fixtures'][case] if size == 81 else exact['silesia'][case]['streams']
            assert streams['candidate'] == expected['uniform-seven-outlined'] and streams['libdeflate'] == expected['libdeflate']

    fix_stats = {role: checks['strict_score'](fixture, role) for role in ('candidate', 'incumbent')}
    silesia_stats = {role: checks['strict_score'](silesia, role) for role in ('candidate', 'parity')}
    assert (fix_stats['candidate']['byte_identical'], fix_stats['candidate']['smaller']) == (74, 7)
    assert silesia_stats['candidate']['byte_identical'] == 12
    assert silesia_stats['candidate']['compressed_bytes'] == silesia_stats['candidate']['libdeflate_compressed_bytes']
    assert silesia_stats['candidate']['compressed_bytes'] == 67_509_984
    roles = ('candidate', 'parity', 'libdeflate')
    sums = {direction: {
        role: sum(row['median_ns_per_call'][role] for row in silesia[direction].values()) / 1e9
        for role in roles}
        for direction in ('forward', 'reverse')}
    times = {role: mean(row[role] for row in sums.values()) for role in roles}
    ratios = {role: times[role] / times['libdeflate'] for role in ('candidate', 'parity')}
    wins = {
        role: facts['strict_timing_wins'] for role, facts in fix_stats.items()
    }
    losses = {
        role: [name for name, record in facts['fixtures'].items()
               if any(record['time_over_libdeflate'][direction] >= 1 for direction in sums)]
        for role, facts in fix_stats.items()
    }
    summary = {
        'fixtures': fix_stats, 'silesia': silesia_stats, 'silesia_direction_seconds': sums,
        'silesia_pooled_seconds': times, 'silesia_over_libdeflate': ratios,
        'fixture_wins': wins, 'fixture_losses': losses, 'build_pins': json.loads((stage / 'uniform-seven-outlined/build-pins.json').read_text()),
        'prior_qualified_seconds': latest['candidate_seconds'], 'goal_seconds': latest['target_seconds'],
    }
    silesia['summary'] = {'sum_mean_of_direction_medians_seconds': times}
    (out / 'full-outlined-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    with gzip.open(out / 'full-outlined-observations.json.gz', 'wt', compresslevel=1) as handle:
        json.dump({'fixtures': fixture, 'silesia': silesia}, handle)
    copyfile(stage / Path(__file__).name, out / Path(__file__).name)
    copyfile(stage / 'qualify-outlined.sh', out / 'qualify-outlined.sh')
    print(json.dumps({k: summary[k] for k in ('fixture_wins', 'fixture_losses', 'silesia_pooled_seconds', 'silesia_over_libdeflate')}, indent=2))


if __name__ == '__main__':
    main()
