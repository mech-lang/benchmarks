"""Time qualified Roc interpreter candidates serially, resuming saved observations."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import time

import roc_v01 as r


# First cover every workload. Then compare the shorter source wherever it differs.
# On the largest bounded interpreter cases, scalar-local N-body was faster than
# both list-based variants, and concise spectral norm was faster than recurrence.
COVERAGE = (
    'regexredux-native-library', 'binarytrees-process-workers', 'nbody-scalar-locals',
    'mandelbrot-process-workers-v2', 'spectralnorm-concise', 'fasta-distribution-table',
    'revcomp-byte-scanner', 'fannkuchredux-process-workers-v2',
    'knucleotide-process-workers-v2', 'pidigits-word-division',
)
VARIANTS = (
    'binarytrees-uniform-box', 'nbody-concise', 'mandelbrot-concise',
    'spectralnorm-recurrence', 'fasta-concise', 'revcomp-translation-map',
    'fannkuchredux-concise', 'knucleotide-concise', 'pidigits-concise',
)


def report(folder):
    path = folder/'full-interpreter'/'report.json'
    return json.loads(path.read_text()) if path.exists() else {}


def completed(folder, result):
    if result.get('status') != 'PASSED':
        return False
    plan_path = folder/'toolchain.json'
    plan = json.loads(plan_path.read_text())
    profile = plan['profiles'][0]
    cases = result['cases']
    if (result['toolchain_sha256'] != r.sha(plan_path) or len(cases) != 3
            or result['benchmark_samples'] != 3 or not result['sources_unchanged']
            or {case['case'] for case in cases} != {'full-1', 'full-2', 'full-3'}
            or not all(c['valid'] and c['execution_mode'] == 'interpreter'
                       and c['source_sha256'] == profile['source_sha256'] and c['name'] == profile['name']
                       and c['n'] == r.FULL[profile['benchmark']][0] for c in cases)):
        raise ValueError(f"Inconsistent completed interpreter report for {folder.name}")
    return True


def wait_for_runner():
    # Another controller can already be timing a cohort when this queue starts.
    with Path('/tmp/mech-clbg-timing.lock').open('a+') as lock:
        while True:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                busy = r.competitors()
                state = r.power()
                ac = 'AC Power' in state['supply'] and all(
                    line.split()[-1] == '0' for line in state['settings'].splitlines()
                    if 'lowpowermode' in line
                )
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)
            if not busy and ac:
                return
            time.sleep(30)


def measure(folder):
    result = report(folder)
    if completed(folder, result):
        return True
    wait_for_runner()
    result = report(folder)
    if completed(folder, result):
        return True
    if result.get('status') == 'FAILED':
        print(f'{folder.name}: previous failed observation retained for inspection', flush=True)
        return False
    output = folder/'full-interpreter'
    if not result and output.is_dir() and not any(output.iterdir()):
        output.rmdir()  # A busy runner can return before creating its first receipt.
    cmd = [sys.executable, str(Path(r.__file__)), '--stage', 'full', '--modes', 'interpreter',
           '--samples', '3', '--plan', str(folder/'toolchain.json'), '--output', str(output),
           '--build-report', str(folder/'build/report.json'), '--bounded-report', str(folder/'bounded/report.json'),
           '--work-review', str(folder/'required-work.json'), '--input-large', str(r.HERE/'.build/inputs/n25000000.fasta'),
           '--input-regex', str(r.HERE/'.build/inputs/n5000000.fasta')]
    if result.get('status') == 'RUNNING':
        cmd.append('--resume')
    print(f'{r.now()} timing {folder.name}', flush=True)
    outcome = subprocess.run(cmd, cwd=r.ROOT)
    return outcome.returncode == 0 and completed(folder, report(folder))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('programs', nargs='*', help='Candidate names, in timing order')
    parser.add_argument('--list', action='store_true', help='Print the queue without starting processes')
    args = parser.parse_args()
    planned = COVERAGE + VARIANTS
    names = args.programs or planned
    if any(name not in planned for name in names) or len(set(names)) != len(names):
        parser.error('Expected distinct candidate names from the interpreter queue')
    if args.list:
        print('\n'.join(names))
        return
    failed = []
    with (r.HERE/'.build/interpreter-queue.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for name in names:
            if not measure(r.HERE/'candidates'/name):
                failed.append(name)
    if failed:
        raise SystemExit('Incomplete interpreter cohorts: ' + ', '.join(failed))


if __name__ == '__main__':
    main()
