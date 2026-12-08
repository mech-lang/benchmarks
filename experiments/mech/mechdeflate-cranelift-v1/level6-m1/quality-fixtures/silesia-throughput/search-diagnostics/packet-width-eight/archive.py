"""Save exact-stream and paired timing evidence for wider C packets."""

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
                           'quality-fixtures/silesia-throughput/search-diagnostics/packet-width-eight')
    groups = {
        'head-eight-full-eight': (('head-eight', 'full-eight'), 'four-predecessors'),
    }
    verification = {}
    timings = {}
    summary = {}
    for name, (variants, control) in groups.items():
        data = loaded(stage / f'verified-{name}.json')
        verification[name] = data
        assert len(data['fixtures']) == 81 and len(data['silesia']) == 12
        for variant in variants:
            assert all(row[variant] == row[control] for row in data['fixtures'].values())
            assert all(row['streams'][variant] == row['streams']['libdeflate'] for row in data['silesia'].values())
            timings[variant], summary[variant] = screen(stage, variant, data, control)

    output.mkdir()
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    with gzip.open(output / 'observations.json.gz', 'wt', compresslevel=1) as handle:
        json.dump({'screen': timings, 'verification': verification}, handle)
    with tarfile.open(output / 'sources.tar.gz', 'w:gz', compresslevel=1) as handle:
        for variants, control in groups.values():
            for variant in variants:
                files = ('lib/hc_matchfinder.h', 'matchfinder.patch', 'build-pins.json', 'commands.json')
                for file in files:
                    handle.add(stage / variant / file, arcname=f'{variant}/{file}')
    for name in ('build.py', 'verify.py', 'archive.py'):
        copyfile(stage / name, output / name)

    rows = []
    for mode, data in summary.items():
        rate = data['candidate_over_libdeflate']
        delta = 100 * (data['candidate_over_control'] - 1)
        times = data['seconds']['mean']
        rows.append(f"| {mode} | {times['candidate']:.6f} s | {times['parity']:.6f} s | "
                    f"{times['libdeflate']:.6f} s | {rate:.4f}× | {delta:+.2f}% |")
    (output / 'README.md').write_text("""# Eight-position heads in the C diagnostic

The existing C comparison worker starts with four positions from
the head and reloads four positions per predecessor packet.
Both variants keep eight positions in each head. The first
stores four in each predecessor row and the second stores
eight. Both retain the exact order and number of eligible
visits across 32 KiB rebases.

Every build reproduced the pinned libdeflate stream on all 81
fixtures and 12 Silesia files. Independent inflation and destination
prefix checks passed. The five-file timing comparison used the
original four-position C worker as its paired control.

| Candidate | Candidate time | Paired C | libdeflate | Candidate / libdeflate | Change vs paired C |
| --- | ---: | ---: | ---: | ---: | ---: |
""" + '\n'.join(rows) + """

[Summary and pins](summary.json) · [Raw timings and verification](observations.json.gz) · [Build inputs](sources.tar.gz)
""")
    print('\n'.join(rows))


if __name__ == '__main__':
    main()
