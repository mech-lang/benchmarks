"""Verify both versions, time boundaries, outputs and balanced run order."""
import json
import math
from datetime import datetime
from statistics import median

from pair import FULL, HERE, PREVIOUS, ROOT, TRIALS
from import_mech_aot import check_cohort, require, sha
from mech_aot_build import VERSIONS, source_path


def verify():
    cohorts = {}
    for folder in (PREVIOUS, HERE):
        cohorts[folder] = check_cohort(ROOT, folder.relative_to(ROOT), FULL,
                                       revision=VERSIONS[folder.name][0], trials=TRIALS)
        for name, program in cohorts[folder][0]['programs'].items():
            require(sha(source_path(folder.name, name)) == program['source_sha256'],
                    f'{folder.name} {name} source')
    old, _, previous = cohorts[PREVIOUS]
    build, runs, current = cohorts[HERE]
    pair = json.loads((HERE / 'paired.json').read_text())
    require(pair['baseline_sha256'] == sha(PREVIOUS / 'build.json')
            and pair['candidate_sha256'] == sha(HERE / 'build.json')
            and pair['pairing_sha256'] == sha(HERE / 'pair.py')
            and pair['process_sha256'] == sha(ROOT / 'tools/qualification/native_process.py'),
            'programs and controllers')
    require(pair['trials'] == TRIALS and len(pair['runs']) == len(FULL) * TRIALS,
            'incomplete comparison')
    finish = datetime.fromisoformat(pair['frozen_utc'])
    require(finish >= datetime.fromisoformat(build['frozen_utc']), 'freeze ordering')
    before = {b: [] for b in FULL}
    for i, (a, b) in enumerate(zip(pair['runs'], runs['runs'], strict=True)):
        name, trial = b['benchmark'], b['trial']
        require((name, trial) == (a['benchmark'], a['trial'])
                and name == list(FULL)[::1 if trial % 2 else -1][i % len(FULL)]
                and trial == 1 + i // len(FULL), 'workload order')
        require(a['binary_sha256'] == old['programs'][name]['binary_sha256']
                and a['command'] == [f'$BASELINE/{name}/app', *b['command'][1:]]
                and a['stdin'] == b['stdin']
                and a['environment'] == b['environment'] == previous[name][0]['environment'],
                name + ' baseline')
        require(a['stdout'] == b['stdout'] and not a['stderr']['bytes'] and not a['exit_code']
                and not a['timed_out'] and 0 < a['elapsed_seconds'] < math.inf,
                name + ' output or timing')
        order = (a, b) if (trial - 1) % 4 in (0, 3) else (b, a)
        left, right = runs['power_samples'][2*i:2*i+2]
        for sample in order:
            start, end = (datetime.fromisoformat(sample[k]) for k in ('started_utc', 'finished_utc'))
            require(finish <= start < end and left['at_utc'] <= sample['started_utc']
                    and sample['finished_utc'] <= right['at_utc'], name + ' ordering or power')
            finish = end
        before[name].append(a['elapsed_seconds'])

    print('Benchmark         Baseline (s)   Rewrite (s)   Speedup   Same object')
    for name in FULL:
        x = median(before[name])
        y = median(r['elapsed_seconds'] for r in current[name])
        same = old['programs'][name]['object_sha256'] == build['programs'][name]['object_sha256']
        print(f'{name:18} {x:12.6f} {y:12.6f} {x/y:9.4f}×   {same}')


if __name__ == '__main__':
    verify()
