"""Verify both versions, time boundaries, outputs and balanced run order."""
import argparse
import json
import shutil
from pathlib import Path
import math
from datetime import datetime
from statistics import median

import refine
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

    refine.verify(refine.FOLDER)
    followup = json.loads((refine.FOLDER / 'observations.json').read_bytes())
    plan = json.loads((refine.FOLDER / 'plan.json').read_bytes())
    require(set(plan['programs']) == {'binarytrees', 'fannkuchredux', 'fasta'}, 'refinement set')
    require(finish <= datetime.fromisoformat(plan['frozen_utc']), 'overlap between studies')
    require(followup['settings'] == runs['power_settings'], 'power policy changed')
    selected = {}
    print('Benchmark         Baseline (s)   Rewrite (s)   Speedup   Same executable')
    for name in sorted(FULL):
        source = source_path(HERE.name, name)
        program = build['programs'][name]
        x = median(before[name])
        y = median(r['elapsed_seconds'] for r in current[name])
        if name in plan['programs']:
            def times(version):
                return median(r['elapsed_seconds'] for r in followup['runs']
                              if r['benchmark'] == name and r['version'] == version)
            require(previous[name][0]['environment'] == current[name][0]['environment'] == {},
                    name + ' follow-up invocation')
            source = refine.FOLDER / (name + '.mec')
            program = plan['programs'][name]
            require(program['emit'] == [build['programs'][name]['emit'][0],
                                       '$BENCHMARKS/' + str(source.relative_to(ROOT)),
                                       *build['programs'][name]['emit'][2:]]
                    and program['environment'] == build['programs'][name]['environment'],
                    name + ' follow-up build')
            x, y = times('baseline'), times('refined')
        selected[name] = source
        same = old['programs'][name]['binary_sha256'] == program['binary_sha256']
        print(f'{name:18} {x:12.6f} {y:12.6f} {x/y:9.4f}×   {same}')
    return selected


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export', type=Path, help='Copy the ten checked sources to a new folder')
    args = parser.parse_args()
    selected = verify()
    if args.export:
        args.export.mkdir(parents=True, exist_ok=False)
        for name, source in selected.items():
            target = args.export / (name + '.mec')
            shutil.copyfile(source, target)
            require(sha(target) == sha(source), name + ' exported source')
