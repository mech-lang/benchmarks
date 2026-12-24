"""Alternate two independent release executables inside each workload round."""
import argparse
import fcntl
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PREVIOUS = HERE.parent / '20261224-01'
sys.path.insert(0, str(ROOT / 'tools/qualification'))

import mech_aot_run as controller
from lean_run import FULL, atom, now, sha
from native_process import one
from record_mech_aot import record

TRIALS = 12


def run(workspace, baseline, candidate, inputs, archive):
    old = json.loads((PREVIOUS / 'build.json').read_bytes())
    old_apps = {b: baseline / b / 'app' for b in FULL}
    if any(sha(app) != old['programs'][b]['binary_sha256'] for b, app in old_apps.items()):
        raise ValueError('Expected the original, qualified baseline binaries')
    options = dict(snapshot=HERE.name, fast_only=True, trials=TRIALS)
    record(candidate, workspace, archive, True, **options)
    paired = dict(baseline_sha256=sha(PREVIOUS / 'build.json'),
                  candidate_sha256=sha(archive / 'build.json'),
                  pairing_sha256=sha(Path(__file__)),
                  process_sha256=sha(Path(one.__code__.co_filename)),
                  trials=TRIALS, frozen_utc=now(), runs=[])
    atom(archive / 'paired.json', paired)

    def launch(command, stdin, directory, timeout, *, environment):
        if directory.name.startswith(('case-', 'input-')):
            return one(command, stdin, directory, timeout, environment=environment)
        name, number = directory.name.rsplit('-', 1)
        trial = int(number)
        if command[0] != candidate / name / 'app':
            raise ValueError('Unexpected candidate command')
        app = old_apps[name]
        program = old['programs'][name]
        if sha(app) != program['binary_sha256']:
            raise ValueError('Baseline binary changed')
        baseline_first = (trial - 1) % 4 in (0, 3)
        results = {}
        for previous in (baseline_first, not baseline_first):
            if controller.preflight() != "Now drawing from 'AC Power'":
                raise RuntimeError('Power changed')
            args = [app, *command[1:]] if previous else command
            folder = directory.with_name('baseline-' + directory.name) if previous else directory
            r = one(args, stdin, folder, timeout, environment=environment)
            if (r['timed_out'] or r['exit_code'] or r['stderr']['bytes']
                    or controller.preflight() != "Now drawing from 'AC Power'"):
                raise RuntimeError(f'Interrupted {directory.name}')
            results[previous] = r
        current, control = results[False], results[True]
        if any(current['stdout'][k] != control['stdout'][k] for k in ('bytes', 'sha256')):
            raise RuntimeError('Different outputs for ' + directory.name)
        # The controller checks the candidate against the pinned corpus.
        Path(control['stdout'].pop('path')).unlink()
        control['stderr'].pop('path')
        control.pop('pid')
        control['command'][0] = f'$BASELINE/{name}/app'
        control['stdin'] = '/dev/null' if str(stdin) == '/dev/null' else '$INPUT/' + stdin.parent.name
        control.update(benchmark=name, trial=trial, environment=environment,
                       binary_sha256=program['binary_sha256'])
        paired['runs'].append(control)
        atom(archive / 'paired.json', paired)
        return current

    # Keep the versioned qualification controller and its per-process clock
    # unchanged. The additional executable runs outside the candidate's clock.
    controller.one = launch
    try:
        controller.measure(candidate, candidate / 'runs.json', TRIALS, inputs)
    finally:
        controller.one = one
    record(candidate, workspace, archive, False, **options)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('workspace', 'baseline', 'candidate', 'inputs', 'archive'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    with open('/tmp/mech-clbg-timing.lock', 'a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(**{k: v.resolve() for k, v in vars(args).items()})
