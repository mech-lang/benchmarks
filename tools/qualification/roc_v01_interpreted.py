"""Time qualified Roc interpreter candidates serially, resuming saved observations."""
import argparse
from contextlib import contextmanager
import fcntl
import json
from pathlib import Path
import statistics
import time

import roc_v01 as r
from roc_v01_summary import authored_platform_lines, pareto_frontier


# First cover every workload. Then compare the shorter source wherever it differs.
# On the largest bounded interpreter cases, scalar-local N-body was faster than
# both list-based variants, and concise spectral norm was faster than recurrence.
COVERAGE = (
    'regexredux-native-library', 'binarytrees-process-workers', 'nbody-scalar-locals',
    'mandelbrot-process-workers-v2', 'spectralnorm-concise', 'fasta-concise',
    'revcomp-byte-scanner', 'fannkuchredux-process-workers-v2',
    'knucleotide-process-workers-v2', 'pidigits-word-division',
)


def candidate_sizes():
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
        if profile['source_sha256'] in excluded:
            continue
        by_benchmark.setdefault(profile['benchmark'],{})[profile['name']]=profile['loc']
        combined_lines[profile['name']]=profile['loc']
    return by_benchmark,combined_lines


def screen_challengers(samples,application_sizes,combined_sizes):
    """Retain measured tradeoffs and contenders within the leading trial range."""
    if not samples:
        return []
    rows=[dict(name=name,loc=application_sizes[name],application_and_binding_loc=combined_sizes[name],
               seconds=statistics.median(times)) for name,times in samples.items()]
    fastest=min(rows,key=lambda row:(row['seconds'],row['loc'],row['name']))['name']
    selected=[fastest]
    for size_field in ('loc','application_and_binding_loc'):
        selected.extend(row['name'] for row in pareto_frontier(rows,size_field))
    upper=max(samples[fastest])
    lower=min(samples[fastest])
    selected.extend(name for name,times in samples.items() if min(times)<=upper and max(times)>=lower)
    return list(dict.fromkeys(selected))


def ranked_queue():
    """Cover all workloads, then time independent length and speed challengers."""
    by_benchmark,combined_lines=candidate_sizes()
    coverage=[]
    shortest=[]
    challengers=[]
    for default in COVERAGE:
        benchmark=default.split('-')[0]
        pool=by_benchmark[benchmark]
        scout=r.HERE/'interpreter-screen'/benchmark/'report.json'
        samples={}
        if scout.exists():
            screen=json.loads(scout.read_text())
            for name,record in screen['programs'].items():
                if name not in pool:
                    continue
                plan,_,_=layout(r.HERE/'candidates'/name)
                trials=record.get('trials',[])
                if ('median_seconds' in record and record['plan_sha256']==r.sha(plan)
                        and len(trials)==screen['rounds'] and all(t['valid'] for t in trials)):
                    times=[t['elapsed_seconds'] for t in trials]
                    assert statistics.median(times)==record['median_seconds']
                    if report(r.HERE/'candidates'/name).get('status')!='FAILED':
                        samples[name]=times
        scored={name:statistics.median(times) for name,times in samples.items()}
        # Large parallel work can amortize startup beyond the screening size.
        # Keep these full-input challengers even if a shorter screen is slower.
        first=default if default in pool else min(pool,key=pool.get)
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
        challengers.extend(screen_challengers(samples,pool,combined_lines))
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


@contextmanager
def idle_runner():
    while True:
        with r.timing_slot() as lease:
            state=r.power()
            modes=[line.split()[-1] for line in state['settings'].splitlines() if 'lowpowermode' in line]
            if 'AC Power' in state['supply'] and modes and all(m=='0' for m in modes) and not r.competitors():
                yield lease
                return
        time.sleep(30)


def measure(folder):
    if completed(folder,report(folder)):
        return True
    # Hold the same lease through input hashing, the three launches and output
    # checks. Concurrent callers re-read the receipt only after acquiring it.
    with idle_runner() as lease:
        result=report(folder)
        if completed(folder,result):
            return True
        if result.get('status')=='FAILED':
            print(f'{folder.name}: previous failed observation retained for inspection',flush=True)
            return False
        plan,proof,output=layout(folder)
        if not result and output.is_dir() and not any(output.iterdir()):
            output.rmdir()
        args=argparse.Namespace(stage='full',modes=['interpreter'],samples=3,programs=[folder.name],
            plan=plan,output=output,build_report=proof/'build/report.json',
            bounded_report=proof/'bounded/report.json',work_review=proof/'required-work.json',
            input_large=r.HERE/'.build/inputs/n25000000.fasta',input_regex=r.HERE/'.build/inputs/n5000000.fasta',
            timeout=21600,resume=result.get('status')=='RUNNING')
        print(f'{r.now()} timing {folder.name}',flush=True)
        try:
            r.run(args,json.loads(plan.read_text()),lease=lease)
        except SystemExit as error:
            if error.code==1 and report(folder).get('status')=='FAILED':
                return False
            raise
        return completed(folder,report(folder))


def screen_candidates(benchmark):
    from roc_v01_screen import RunnerBusy, screen
    sources,_=candidate_sizes()
    folders=[r.HERE/'candidates'/name for name in sources[benchmark]]
    while True:
        try:
            screen(benchmark,folders)
            return
        except RunnerBusy:
            time.sleep(30)


def measure_portfolio():
    benchmarks=[name.split('-')[0] for name in COVERAGE]
    considered=set()
    failures=[]
    # Get one complete comparison for each workload before spending more time
    # on alternatives. Recheck the rankings after failures or new screen data.
    for coverage_only in (True,False):
        for benchmark in benchmarks:
            pool=candidate_sizes()[0][benchmark]
            if coverage_only and any(completed(folder,report(folder)) for folder in
                                     (r.HERE/'candidates'/name for name in pool)):
                continue
            screen_candidates(benchmark)
            while True:
                options=[name for name in ranked_queue() if name in pool and name not in considered]
                if not options:
                    break
                name=options[0]
                considered.add(name)
                if measure(r.HERE/'candidates'/name):
                    if coverage_only:
                        break
                else:
                    failures.append(name)
    return failures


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
    with (r.HERE/'.build/interpreter-queue.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.programs:
            failed=[name for name in names if not measure(r.HERE/'candidates'/name)]
        else:
            failed=measure_portfolio()
    if failed:
        raise SystemExit('Incomplete interpreter cohorts: ' + ', '.join(failed))


if __name__ == '__main__':
    main()
