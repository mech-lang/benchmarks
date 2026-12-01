"""Time qualified Roc interpreter candidates serially, resuming saved observations."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import time

import roc_v01 as r
from roc_v01_summary import authored_platform_lines


# First cover every workload. Then compare the shorter source wherever it differs.
# On the largest bounded interpreter cases, scalar-local N-body was faster than
# both list-based variants, and concise spectral norm was faster than recurrence.
COVERAGE = (
    'regexredux-native-library', 'binarytrees-process-workers', 'nbody-scalar-locals',
    'mandelbrot-process-workers-v2', 'spectralnorm-concise', 'fasta-concise',
    'revcomp-byte-scanner', 'fannkuchredux-process-workers-v2',
    'knucleotide-process-workers-v2', 'pidigits-word-division',
)
def ranked_queue():
    """Cover all workloads, then time independent length and speed challengers."""
    by_benchmark={}
    combined_lines={}
    excluded=r.exclusions()
    for plan_path in sorted((r.HERE/'candidates').glob('*/toolchain.json')):
        folder=plan_path.parent
        work=folder/'required-work.json'
        bounded=folder/'bounded/report.json'
        if not work.exists() or not bounded.exists():
            continue
        plan=json.loads(plan_path.read_text())
        profile=plan['profiles'][0]
        proof=json.loads(work.read_text())
        if (profile['source_sha256'] in excluded or proof['status']!='PASSED_SOURCE_AND_BOUNDED_ALLOCATION_REVIEW'
                or proof['sources'][profile['source']]!=profile['source_sha256'] or proof['bounded']['sha256']!=r.sha(bounded)):
            continue
        by_benchmark.setdefault(profile['benchmark'],{})[profile['name']]=profile['loc']
        combined_lines[profile['name']]=profile['loc']+sum(authored_platform_lines(plan).values())
    for profile in json.loads((r.HERE/'toolchain.json').read_text())['profiles']:
        by_benchmark[profile['benchmark']][profile['name']]=profile['loc']
        combined_lines[profile['name']]=profile['loc']
    coverage=[]
    shortest=[]
    challengers=[]
    for default in COVERAGE:
        benchmark=default.split('-')[0]
        pool=by_benchmark[benchmark]
        scout=r.HERE/'interpreter-screen'/benchmark/'report.json'
        scored={}
        if scout.exists():
            screen=json.loads(scout.read_text())
            for name,record in screen['programs'].items():
                plan,_,_=layout(r.HERE/'candidates'/name)
                if name in pool and record.get('median_seconds') and record['plan_sha256']==r.sha(plan):
                    scored[name]=record['median_seconds']
        # Large parallel work can amortize startup beyond the screening size.
        # Keep these full-input challengers even if a shorter screen is slower.
        first=default
        if benchmark=='pidigits' and 'pidigits-gmp' in pool:
            first='pidigits-gmp'
        elif benchmark=='mandelbrot' and 'mandelbrot-interleaved-rows' in scored and default in scored:
            first=min((default,'mandelbrot-interleaved-rows'),key=scored.get)
        elif benchmark=='fasta' and scored:
            first=min(scored,key=scored.get)
        coverage.append(first)
        minimum=min(pool.values())
        shortest.extend(sorted((name for name,loc in pool.items() if loc==minimum),
                               key=lambda name:(scored.get(name,float('inf')),name)))
        # Include compact versions that use the stock platform. A short Roc
        # entry point can require more locally written code in its bindings.
        # If a candidate failed at full size, also time the next viable one.
        viable=[name for name in pool if report(r.HERE/'candidates'/name).get('status')!='FAILED']
        if viable:
            for sizes in (pool,combined_lines):
                minimum_viable=min(sizes[name] for name in viable)
                shortest.extend(name for name in sorted(viable) if sizes[name]==minimum_viable)
        if scored:
            challengers.append(min(scored,key=scored.get))
        # Retain the manually reviewed vector and recurrence alternatives: their
        # work per inner iteration differs enough to change full-input rankings.
        for name in ('fannkuchredux-vector','spectralnorm-recurrence','knucleotide-local-map',
                     'mandelbrot-interleaved-rows','mandelbrot-process-workers-v2'):
            if name in pool:
                challengers.append(name)
    return tuple(dict.fromkeys(coverage+shortest+challengers))


def layout(folder):
    if (folder/'toolchain.json').is_file():
        return folder/'toolchain.json',folder,folder/'full-interpreter'
    plan=r.HERE/'toolchain.json'
    if folder.name not in {p['name'] for p in json.loads(plan.read_text())['profiles']}:
        raise ValueError(f'Unknown Roc program {folder.name}')
    return plan,r.HERE,r.HERE/'base-interpreter'/folder.name


def report(folder):
    _,_,output=layout(folder)
    path = output/'report.json'
    return json.loads(path.read_text()) if path.exists() else {}


def completed(folder, result):
    if result.get('status') != 'PASSED':
        return False
    plan_path,_,_ = layout(folder)
    plan = json.loads(plan_path.read_text())
    profile = next(p for p in plan['profiles'] if p['name']==folder.name)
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
    plan,proof,output=layout(folder)
    if not result and output.is_dir() and not any(output.iterdir()):
        output.rmdir()  # A busy runner can return before creating its first receipt.
    cmd = [sys.executable, str(Path(r.__file__)), '--stage', 'full', '--modes', 'interpreter',
           '--samples', '3', '--programs', folder.name, '--plan', str(plan), '--output', str(output),
           '--build-report', str(proof/'build/report.json'), '--bounded-report', str(proof/'bounded/report.json'),
           '--work-review', str(proof/'required-work.json'), '--input-large', str(r.HERE/'.build/inputs/n25000000.fasta'),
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
    planned = ranked_queue()
    names = args.programs or planned
    if len(set(names))!=len(names) or any(Path(name).name!=name for name in names):
        parser.error('Expected distinct, qualified candidate names')
    for name in names:
        plan,proof,_=layout(r.HERE/'candidates'/name)
        profile=next(p for p in json.loads(plan.read_text())['profiles'] if p['name']==name)
        if not (proof/'required-work.json').is_file() or profile['source_sha256'] in r.exclusions():
            parser.error('Unqualified source: '+name)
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
