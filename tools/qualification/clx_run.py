"""Build, check and time native Lua programs serially with the suite mutex."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import statistics
import subprocess
import time

from lean_run import ROOT, CORPUS, FULL, atom, energy_output, now, one, sha

HERE = ROOT / 'experiments/lua/clx-0.6.0'
BUILD = HERE / '.build'
STDIN = {'revcomp', 'knucleotide', 'regexredux'}


def idle():
    active = subprocess.check_output(['/bin/ps', '-axo', 'pid,comm'], text=True)
    names = {'cargo', 'rustc', 'rustdoc', 'cc', 'clang', 'clang++', 'clx', 'roc',
             'lean', 'leanc', 'lake', 'julia', 'hyperfine', 'luau', 'lua'}
    competing = [line for line in active.splitlines()[1:]
                 if Path(line.split(maxsplit=1)[1]).name in names]
    if competing:
        raise RuntimeError('Competing work: ' + repr(competing))
    power = subprocess.check_output(['/usr/bin/pmset', '-g', 'batt'], text=True)
    settings = subprocess.check_output(['/usr/bin/pmset', '-g', 'custom'], text=True)
    assert 'AC Power' in power and 'lowpowermode         0' in settings
    return {'power': power.strip(), 'settings': settings, 'competing_jobs': competing}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['build', 'bounded', 'full', 'input'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--benchmarks', nargs='*')
    parser.add_argument('--samples', type=int, default=3)
    parser.add_argument('--input-large', type=Path)
    parser.add_argument('--input-regex', type=Path)
    parser.add_argument('--bounded-report', type=Path, default=HERE / 'bounded-all-v2/report.json')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    plan = json.loads((HERE / 'toolchain.json').read_text())
    profiles = {p['benchmark']: p for p in plan['profiles']}
    benches = args.benchmarks or list(profiles)
    sources = {p['source']: sha(ROOT / p['source']) for p in plan['profiles']}
    assert all(sources[p['source']] == p['source_sha256'] for p in plan['profiles'])
    report = dict(schema='clx-execution.v1', mode=args.mode, status='RUNNING',
                  started_utc=now(), sources=sources, controller_sha256=sha(__file__),
                  toolchain=plan, cases=[], timing_boundary='Complete native executable process: launch, startup, input, all computation and output, shutdown. Compilation excluded.')
    save = lambda: atom(args.output / 'report.json', report)
    with open('/tmp/mech-clbg-timing.lock', 'a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        report['common_mutex_inode'] = os.fstat(lock.fileno()).st_ino
        report['environment_before'] = idle()
        save()
        if args.mode == 'build':
            BUILD.mkdir(exist_ok=True)
            assert sha(plan['compiler']) == plan['compiler_sha256']
            for b in benches:
                flags = profiles[b].get('build_flags', plan['build_flags'])
                command = [plan['compiler'], *flags, str(ROOT / profiles[b]['source']), '--output', str(BUILD / b)]
                row = one(command, '/dev/null', args.output / b, 300)
                row['benchmark'] = b
                report['cases'].append(row)
                save()
                print(b, 'build', row['exit_code'], round(row['elapsed_seconds'], 3), flush=True)
                if row['exit_code']:
                    report['status'] = 'FAILED'
                    save()
                    raise SystemExit(1)
            report['binaries'] = {b: sha(BUILD / b) for b in benches}
        elif args.mode == 'input':
            for label, n, expected in [('large', 25000000, FULL['fasta'][2]),
                                       ('regex', 5000000, None)]:
                row = one([str(BUILD / 'fasta'), str(n)], '/dev/null', args.output / label, 600)
                # Large input is independently known. The small input uses the
                # same qualified FASTA source and is checked against full regex output.
                row['valid'] = row['exit_code'] == 0 and (n != 25000000 or row['stdout']['sha256'] == expected)
                row['benchmark'] = 'fasta'
                report['cases'].append(row)
                assert row['valid'], row
        else:
            pins = {b: sha(BUILD / b) for b in benches}
            report['binaries'] = pins
            manifest = json.loads((CORPUS / 'manifest.json').read_text())
            report['corpus_sha256'] = sha(CORPUS / 'manifest.json')
            if args.mode == 'bounded':
                cases = [c for c in manifest['cases'] if c['benchmark'] in benches]
            else:
                bounded = json.loads(args.bounded_report.read_text())
                assert bounded['status'] == 'PASSED' and bounded['sources'] == sources
                assert all(bounded['binaries'][b] == pins[b] for b in benches)
                report['bounded_prerequisite_sha256'] = sha(args.bounded_report)
                cases = [dict(benchmark=b, case=f'full-{i}', n=FULL[b][0], expected_exit=0)
                         for i in range(1, args.samples + 1) for b in benches]
                if args.input_large:
                    assert sha(args.input_large) == FULL['fasta'][2]
                    report['input_large'] = dict(path=str(args.input_large), sha256=sha(args.input_large))
                report['input_pins'] = {str(p): dict(bytes=p.stat().st_size, sha256=sha(p))
                                        for p in (args.input_large, args.input_regex) if p is not None}
            for i, case in enumerate(cases):
                b = case['benchmark']
                assert sha(BUILD / b) == pins[b]
                assert all(sha(ROOT / p) == v for p, v in sources.items())
                before = idle() if args.mode == 'full' else None
                command = [str(BUILD / b)] + ([] if b in STDIN else [str(case['n'])])
                stdin = (CORPUS / case['stdin']['path'] if args.mode == 'bounded' else
                         args.input_regex if b == 'regexredux' else
                         args.input_large if b in STDIN else Path('/dev/null'))
                directory = args.output / f'{i+1:03d}-{b}-{case["case"]}'
                report['active'] = dict(benchmark=b, case=case['case'], started_utc=now())
                save()
                row = one(command, stdin, directory, 120 if args.mode == 'bounded' else 21600)
                raw = (directory / 'stdout.bin').read_bytes() if args.mode == 'bounded' or b == 'nbody' else None
                if case['expected_exit'] == 'nonzero':
                    err = (directory / 'stderr.bin').read_bytes()
                    valid = row['exit_code'] != 0 and str(case['expected_invalid_byte']).encode() in err and raw == b'>r\n'
                elif args.mode == 'bounded':
                    expected = CORPUS / case['expected']['path']
                    assert sha(expected) == case['expected']['sha256']
                    valid = row['exit_code'] == 0 and row['stderr']['bytes'] == 0 and (energy_output(raw, expected.read_bytes()) if b == 'nbody' else raw == expected.read_bytes())
                elif b == 'nbody':
                    valid = row['exit_code'] == 0 and row['stderr']['bytes'] == 0 and energy_output(raw, b'-0.169075164\n-0.169059907\n')
                else:
                    valid = row['exit_code'] == 0 and row['stderr']['bytes'] == 0 and row['stdout']['bytes'] == FULL[b][1] and row['stdout']['sha256'] == FULL[b][2]
                row.update(benchmark=b, case=case['case'], valid=valid)
                if args.mode == 'full':
                    row['environment_before'] = before
                    row['environment_after'] = idle()
                report['cases'].append(row)
                report['active'] = None
                save()
                print(f'{i+1}/{len(cases)} {b} {case["case"]}: {"PASS" if valid else "FAIL"} ({row["elapsed_seconds"]:.3f}s)', flush=True)
                if not valid and args.mode == 'full':
                    report['status'] = 'FAILED'
                    save()
                    raise SystemExit(1)
                if args.mode == 'full' and row['stdout']['bytes'] > 1000000:
                    (directory / 'stdout.bin').unlink()
                    row['stdout']['retained'] = False
            report['results'] = {b: dict(samples_seconds=[r['elapsed_seconds'] for r in report['cases'] if r['benchmark'] == b],
                                        median_seconds=statistics.median(r['elapsed_seconds'] for r in report['cases'] if r['benchmark'] == b)) for b in benches}
        report['environment_after'] = idle()
        report['status'] = 'PASSED' if all(r.get('valid', r['exit_code'] == 0) for r in report['cases']) else 'FAILED'
        report['finished_utc'] = now()
        save()


if __name__ == '__main__':
    main()
