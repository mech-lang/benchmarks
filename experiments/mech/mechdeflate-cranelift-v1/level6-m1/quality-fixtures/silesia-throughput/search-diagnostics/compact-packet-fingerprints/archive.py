"""Save C packet census, correctness and paired timing evidence."""

import gzip
import json
from pathlib import Path
from shutil import copyfile
from statistics import mean
import tarfile


def loaded(path):
    return json.loads(path.read_text())


def screen(stage, mode, verification, baseline):
    folder = stage / f'{mode}-timing'
    raw = {key: loaded(folder / f'{key}.json')
           for key in ('forward', 'reverse', 'verified', 'pins')}
    roles = ('candidate', 'parity', 'libdeflate')
    pins = verification['worker_sha256']
    assert raw['pins']['actor_sha256'] == {
        role: pins[worker] for role, worker in zip(roles, (mode, baseline, 'libdeflate'), strict=True)}
    assert all(check['candidate'] == check['parity'] == check['libdeflate']
               for check in raw['verified'].values())
    totals = {}
    for direction in ('forward', 'reverse'):
        cases = raw[direction]
        assert len(cases) == 5 and all(len(row['blocks']) == 6 for row in cases.values())
        assert cases.keys() == raw['verified'].keys()
        totals[direction] = {
            role: sum(row['median_ns_per_call'][role] for row in cases.values()) / 1e9
            for role in roles
        }
    pooled = {role: mean(row[role] for row in totals.values()) for role in roles}
    return raw, {
        'seconds': {**totals, 'mean': pooled},
        'candidate_over_libdeflate': pooled['candidate'] / pooled['libdeflate'],
        'candidate_over_control': pooled['candidate'] / pooled['parity'],
        'comparison': baseline, 'worker_sha256': pins[mode],
    }


def main():
    stage = Path(__file__).resolve().parent
    lab = stage.parent.parent
    output = lab.parent / ('benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/'
                           'quality-fixtures/silesia-throughput/search-diagnostics/compact-packet-fingerprints')
    verified = loaded(stage / 'verified-relative-cached-cache-count.json')
    assert len(verified['fixtures']) == 81 and len(verified['silesia']) == 12
    for row in verified['fixtures'].values():
        assert all(record == row['libdeflate'] for record in row.values())
    for row in verified['silesia'].values():
        checks = row['streams']
        assert all(record == checks['libdeflate'] for record in checks.values())
    groups = {'relative': 'four-predecessors', 'cached': 'relative'}
    extras = {name: loaded(stage / f'{name}.json') for name in ('packet-census', 'cache-counts')}
    pairs = {variant: screen(stage, variant, verified, control) for variant, control in groups.items()}
    timings = {variant: raw for variant,(raw, _) in pairs.items()}
    summary = {variant: stats for variant,(_, stats) in pairs.items()}

    output.mkdir()
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    with gzip.open(output / 'observations.json.gz', 'wt', compresslevel=1) as handle:
        json.dump({'screen': timings, 'verification': verified, 'censuses': extras}, handle)
    with tarfile.open(output / 'sources.tar.gz', 'w:gz', compresslevel=1) as handle:
        for variant in ('census', 'relative', 'cached', 'cache-count'):
            for file in ('lib/hc_matchfinder.h', 'matchfinder.patch', 'build-pins.json'):
                handle.add(stage / variant / file, arcname=f'{variant}/{file}')
    for name in ('build-c.py', 'verify.py', 'census.h', 'relative-packets.h', 'relative-search.h',
                 'archive.py', 'census.py', 'count-cache.py', 'check-packets.py', 'packet-census.json',
                 'cache-counts.json'):
        copyfile(stage / name, output / name)

    rows = []
    for mode, data in summary.items():
        rate = data['candidate_over_libdeflate']
        delta = 100 * (data['candidate_over_control'] - 1)
        times = data['seconds']['mean']
        rows.append(f"| {mode} | {times['candidate']:.6f} s | {times['parity']:.6f} s | "
                    f"{times['libdeflate']:.6f} s | {rate:.4f}× | {delta:+.2f}% |")
    print('\n'.join(rows))


if __name__ == '__main__':
    main()
