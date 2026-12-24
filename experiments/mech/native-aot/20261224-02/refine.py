"""Rebuild and check the changed programs, then run all six execution orders twice."""
import argparse
import fcntl
import json
import os
import subprocess
import tempfile
from datetime import datetime
from itertools import permutations
from statistics import median
from pathlib import Path

from pair import FULL, HERE, PREVIOUS, ROOT, TRIALS, atom, now, one, sha
from import_mech_aot import CORPUS, require
from mech_aot_run import inspect, preflight
from native_policy import check_recipe, floating_work

FOLDER = HERE / 'refined'
BASE = json.loads((PREVIOUS / 'build.json').read_text())
FIRST = json.loads((HERE / 'build.json').read_text())
PROGRAMS = sorted(p.stem for p in FOLDER.glob('*.mec'))
ORDERS = list(permutations(('baseline', 'first', 'refined')))
POWER = "Now drawing from 'AC Power'"


def schedule():
    for trial in range(1, TRIALS + 1):
        for b in PROGRAMS[::1 if trial % 2 else -1]:
            for label in ORDERS[(trial - 1) % len(ORDERS)]:
                yield trial, b, label


def freeze(workspace, build):
    recipe = {k: str(v) for k, v in [('$MECH', workspace), ('$BUILD', build),
                                     ('$BENCHMARKS', ROOT)]}
    def expand(value):
        for key, path in recipe.items():
            value = value.replace(key, path)
        return value
    compiler = workspace / 'target/release/mech-native-source'
    runtime = workspace / 'target/release/libmech_gpu.rlib'
    require(sha(compiler) == FIRST['compiler_files']['mech-native-source']
            and sha(runtime) == FIRST['application_runtime_files']['mech_gpu'], 'release toolchain')
    build.mkdir(parents=True, exist_ok=False)
    plans = {}
    for b in PROGRAMS:
        source = FOLDER / (b + '.mec')
        old = FIRST['programs'][b]
        emit = old['emit'].copy()
        emit[1] = '$BENCHMARKS/' + str(source.relative_to(ROOT))
        env = {k: v for k, v in os.environ.items() if not k.startswith('MECH_')}
        env.update(old['environment'])
        for command in (emit, old['link']):
            subprocess.run(list(map(expand, command)), cwd=workspace, env=env, check=True)
        obj = build / b / 'mech-control.o'
        app = build / b / 'app'
        p = dict(emit=emit, link=old['link'], environment=old['environment'],
                 binary_sha256=sha(app), binary_bytes=app.stat().st_size,
                 source_sha256=sha(source), object_sha256=sha(obj))
        if b == 'fasta':
            p['floating_work'] = floating_work(obj)
        check_recipe(b, p, obj)
        plans[b] = p
    plan = dict(baseline_sha256=sha(PREVIOUS / 'build.json'), first_sha256=sha(HERE / 'build.json'),
                controller_sha256=sha(Path(__file__)), process_sha256=sha(Path(one.__code__.co_filename)),
                frozen_utc=now(), trials=TRIALS, programs=plans)
    atom(build / 'plan.json', plan)
    return plan


def check_power(settings):
    require(preflight() == POWER and inspect('pmset', '-g', 'custom') == settings
            and 'lowpowermode0' in ''.join(settings.partition('AC Power:')[2].split()), 'power')


def measure(workspace, baseline, first, build):
    plan = freeze(workspace, build)
    apps = dict(baseline=baseline, first=first, refined=build)
    identities = dict(baseline=BASE, first=FIRST, refined=plan)
    settings = inspect('pmset', '-g', 'custom')
    result = dict(plan_sha256=sha(build / 'plan.json'), hardware=inspect('sysctl', '-n', 'machdep.cpu.brand_string'),
                  settings=settings, power=POWER, corpus_sha256=sha(CORPUS / 'manifest.json'),
                  bounded=[], runs=[])
    require('Apple M3' in result['hardware'], 'host')
    check_power(settings)
    with tempfile.TemporaryDirectory() as tmp:
        for c in json.loads((CORPUS / 'manifest.json').read_text())['cases']:
            b = c['benchmark']
            if b not in PROGRAMS:
                continue
            r = one([build / b / 'app', str(c['n'])], CORPUS / c['stdin']['path'],
                    Path(tmp) / str(len(result['bounded'])), 60)
            result['bounded'].append(dict(benchmark=b, case=c['case'], exit=r['exit_code'],
                                          stderr_bytes=r['stderr']['bytes'], sha256=r['stdout']['sha256']))
            require(not r['timed_out'], 'case timeout')
        check_cases(result)
        for trial, b, label in schedule():
            app = apps[label] / b / 'app'
            digest = identities[label]['programs'][b]['binary_sha256']
            require(sha(app) == digest, b + ' binary changed')
            n, size, expected = FULL[b]
            check_power(settings)
            r = one([app, str(n)], '/dev/null', Path(tmp) / f'{trial}-{b}-{label}', 60)
            check_power(settings)
            require(not r['timed_out'] and not r['exit_code'] and not r['stderr']['bytes']
                    and (r['stdout']['bytes'], r['stdout']['sha256']) == (size, expected), b + ' output')
            Path(r['stdout'].pop('path')).unlink()
            r['stderr'].pop('path')
            r.pop('pid')
            r['command'][0] = f'${label.upper()}/{b}/app'
            r.update(benchmark=b, trial=trial, version=label, binary_sha256=digest)
            result['runs'].append(r)
            atom(build / 'observations.json', result)
            print(trial, b, label, r['elapsed_seconds'], flush=True)


def check_cases(result):
    cases = [c for c in json.loads((CORPUS / 'manifest.json').read_text())['cases']
             if c['benchmark'] in PROGRAMS]
    for c, r in zip(cases, result['bounded'], strict=True):
        require((r['benchmark'], r['case']) == (c['benchmark'], c['case']), 'case identity')
        if c['expected_exit'] == 'nonzero':
            require(r['exit'] != 0 and r['stderr_bytes'] > 0, 'invalid input')
        else:
            require(not r['exit'] and not r['stderr_bytes'] and r['sha256'] == c['expected']['sha256'],
                    'bounded output')


def verify(folder):
    plan = json.loads((folder / 'plan.json').read_text())
    result = json.loads((folder / 'observations.json').read_text())
    require(plan['baseline_sha256'] == sha(PREVIOUS / 'build.json')
            and plan['first_sha256'] == sha(HERE / 'build.json')
            and plan['controller_sha256'] == sha(Path(__file__))
            and plan['process_sha256'] == sha(Path(one.__code__.co_filename))
            and result['plan_sha256'] == sha(folder / 'plan.json')
            and result['corpus_sha256'] == sha(CORPUS / 'manifest.json'), 'identities')
    require(set(plan['programs']) == set(PROGRAMS) and plan['trials'] == TRIALS
            and 'Apple M3' in result['hardware'] and result['power'] == POWER
            and 'lowpowermode0' in ''.join(result['settings'].partition('AC Power:')[2].split()), 'host and plan')
    check_cases(result)
    for b, program in plan['programs'].items():
        check_recipe(b, program)
        require(sha(FOLDER / (b + '.mec')) == program['source_sha256']
                and program['link'] == FIRST['programs'][b]['link'], 'program and link')
    builds = dict(baseline=BASE, first=FIRST, refined=plan)
    end = datetime.fromisoformat(plan['frozen_utc'])
    for (trial, b, label), r in zip(schedule(), result['runs'], strict=True):
        start, stop = (datetime.fromisoformat(r[k]) for k in ('started_utc', 'finished_utc'))
        require((trial, b, label) == (r['trial'], r['benchmark'], r['version']) and end <= start < stop
                and r['binary_sha256'] == builds[label]['programs'][b]['binary_sha256']
                and r['command'] == [f'${label.upper()}/{b}/app', str(FULL[b][0])] and r['stdin'] == '/dev/null'
                and (r['stdout']['bytes'], r['stdout']['sha256']) == FULL[b][1:]
                and not r['timed_out'] and not r['exit_code'] and not r['stderr']['bytes']
                and r['elapsed_seconds'] > 0, 'process receipt')
        end = stop
    for b in PROGRAMS:
        times = [median(r['elapsed_seconds'] for r in result['runs']
                        if r['version'] == label and r['benchmark'] == b) for label in builds]
        print(b, *times, 'speedup', times[0] / times[2])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, nargs=4, metavar=('WORKSPACE', 'BASELINE', 'FIRST', 'BUILD'))
    args = parser.parse_args()
    if args.run:
        with open('/tmp/mech-clbg-timing.lock', 'a+') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            measure(*(p.resolve() for p in args.run))
        verify(args.run[-1])
    else:
        verify(FOLDER)
