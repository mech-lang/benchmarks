"""Build and verify Blood applications and measure fresh native processes in isolation."""
import argparse
import fcntl
import json
import os
import platform
import shutil
import statistics
import subprocess
from pathlib import Path

from lean_run import ROOT, FULL, CORPUS, now, sha, atom, one, energy_output
from clx_run import idle as idle_host

PACKET = ROOT / 'experiments/blood/0.0.19'
RELEASE = '2d107f137191b2c89b36998034017627a48fbf34'
COMPILER = '32d3a8daea9302f9bef714a485a422583c6639af40398ab4aebd96c79e736ca8'
REGEX_INPUT = (50833411, '97197f5957a12f8a859ba7edff6d97994daa18afacd77db21fa68c6f2e447e38')
INPUTS = {'knucleotide': 'large', 'revcomp': 'large', 'regexredux': 'regex'}
ORDER = ['nbody', 'spectralnorm', 'mandelbrot', 'fannkuchredux', 'pidigits',
         'binarytrees', 'fasta', 'revcomp', 'regexredux', 'knucleotide']
AUTHOR = {'nbody': 'nbody', 'spectralnorm': 'spectral-norm', 'mandelbrot': 'mandelbrot',
          'fannkuchredux': 'fannkuch-redux', 'binarytrees': 'binary-trees'}
AUTHOR_REV = 'a093f1b164ce82a11b5e2d418816631dace3a19e'
VARIANTS = ['fast', 'compact', 'author']


def inspect(*cmd):
    return subprocess.check_output(cmd, text=True).strip()


def idle():
    state = idle_host()
    jobs = [line for line in inspect('/bin/ps', '-axo', 'pid,comm').splitlines()[1:]
            if Path(line.split(maxsplit=1)[1]).name in {'blood', 'blood-dev', 'ld', 'swiftc', 'cc1'}]
    if jobs:
        raise RuntimeError(f'Active compiler jobs: {jobs}')
    return state


def prepare(args, build):
    assert sha(args.compiler) == COMPILER
    gmp = Path('/opt/homebrew/opt/gmp/lib/libgmp.10.dylib').resolve()
    host = dict(hardware=inspect('sysctl', '-n', 'hw.model', 'machdep.cpu.brand_string', 'hw.memsize'),
                os=inspect('sw_vers'), platform=platform.platform(), clang=inspect('clang', '--version'),
                gmp=dict(path=str(gmp), sha256=sha(gmp)))
    assert 'Apple M3' in host['hardware']
    plan = dict(version='0.0.19', compiler=str(args.compiler), compiler_sha256=COMPILER,
                version_output=inspect(args.compiler, '--version'), repository='https://github.com/anomalyco/blood',
                revision=RELEASE, archive_sha256='7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128',
                release_url='https://github.com/anomalyco/blood/releases/download/v0.0.19/blood-0.0.19-macos-arm64.tar.gz',
                host=host, profiles={})
    workspace = build / 'regex'
    workspace.mkdir(parents=True)
    shutil.copy(PACKET/'manifests/workspace.blood', workspace/'workspace.blood')
    # Extract only the upstream library and its test dependency at the release tag.
    archive = subprocess.check_output(['git', '-C', args.upstream, 'archive', RELEASE, 'pkg/regex', 'pkg/verify'])
    subprocess.run(['tar', '-xf', '-', '-C', workspace], input=archive, check=True)
    plan['regex_tree'] = inspect('git', '-C', args.upstream, 'rev-parse', RELEASE+':pkg/regex')
    for variant in VARIANTS:
        for bench in ORDER:
            if variant == 'author' and bench not in AUTHOR:
                continue
            name = variant+'-'+bench
            kind = 'regex' if bench == 'regexredux' else 'gmp' if name == 'fast-pidigits' else 'native'
            pkg = workspace/'app' if kind == 'regex' else build/kind
            if variant == 'author':
                kind, pkg = name, build/'original'
            folder = pkg if variant == 'author' else pkg/'src'
            folder.mkdir(parents=True, exist_ok=True)
            manifest = PACKET/f'manifests/{kind}.blood'
            shutil.copy(manifest, pkg/'package.blood')
            source = PACKET/f'source/{variant}/{bench}.blood'
            shutil.copy(source, folder/'main.blood')
            exe = build/name
            cmd = [str(args.compiler), 'build', '--release', '--opt', '3', '-o', str(exe)]
            log = subprocess.run(cmd, cwd=pkg, text=True, capture_output=True, timeout=300)
            if log.returncode:
                raise RuntimeError(log.stderr + log.stdout)
            assert sha(folder/'main.blood') == sha(source)
            plan['profiles'][name] = dict(benchmark=bench, variant=variant, source=str(source.relative_to(ROOT)),
                 source_sha256=sha(source), manifest=str(manifest.relative_to(ROOT)), manifest_sha256=sha(manifest),
                 cwd=str(pkg), build_command=cmd, build_output=log.stdout+log.stderr,
                 binary_sha256=sha(exe), binary_bytes=exe.stat().st_size, linkage=inspect('otool', '-L', str(exe)))
            if variant == 'author':
                p = plan['profiles'][name]
                url = 'https://github.com/anomalyco/blood-benchmarks/blob/' + AUTHOR_REV
                p['upstream'] = url + '/benches/clbg-kernels/' + AUTHOR[bench] + '/main.blood'
                p['git_blob'] = inspect('git', 'hash-object', source)
            print('built', name, flush=True)
    return plan


def bounded(plan, build, output):
    corpus = json.loads((CORPUS/'manifest.json').read_text())['cases']
    assert len(corpus) == 149
    checks = []
    for name,p in plan['profiles'].items():
        b = p['benchmark']
        for c in (r for r in corpus if r['benchmark'] == b):
            cmd = [build/name] + ([] if b in INPUTS else [str(c['n'])])
            stdin = CORPUS/c['stdin']['path']
            assert sha(stdin) == c['stdin']['sha256']
            row = one(cmd, stdin, build/'bounded'/name/c['case'], 120)
            raw = Path(row['stdout']['path']).read_bytes()
            if c['expected_exit'] == 'nonzero':
                err = Path(row['stderr']['path']).read_bytes()
                valid = row['exit_code'] != 0 and str(c['expected_invalid_byte']).encode() in err and raw == b'>r\n'
            else:
                expected = CORPUS/c['expected']['path']
                assert sha(expected) == c['expected']['sha256']
                valid = row['exit_code'] == 0 and not row['stderr']['bytes'] and (
                    energy_output(raw, expected.read_bytes()) if b == 'nbody' else raw == expected.read_bytes())
            assert valid and not row['timed_out'], (name,c,row)
            checks.append(dict(profile=name, case=c['case'], exit_code=row['exit_code'],
                               stdout=row['stdout']['sha256'], stderr=row['stderr']['sha256'], valid=valid))
    atom(output/'bounded.json', dict(status='PASSED', cases=checks, corpus_sha256=sha(CORPUS/'manifest.json'),
                                    toolchain_sha256=sha(output/'toolchain.json')))
    print('bounded', len(checks), 'passed', flush=True)


def inputs(build, output):
    records = {}
    for label,n,expected in [('large', 25000000, FULL['fasta'][1:]), ('regex', 5000000, REGEX_INPUT)]:
        row = one([build/'fast-fasta', str(n)], '/dev/null', build/'inputs'/label, 300)
        assert row['exit_code'] == 0 and not row['stderr']['bytes']
        assert (row['stdout']['bytes'], row['stdout']['sha256']) == expected
        records[label] = row
    atom(output/'inputs.json', records)
    return records


def run(args):
    output = args.output.resolve()
    build = output/'.build'
    if not (args.resume or args.preflight):
        output.mkdir(parents=True, exist_ok=False)
        build.mkdir()
        plan = prepare(args, build)
        atom(output/'toolchain.json', plan)
        bounded(plan, build, output)
        records = inputs(build, output)
        report = dict(schema='blood-native.v1', status='RUNNING', started_utc=now(), cases=[], results={},
                      controller_sha256=sha(__file__), toolchain_sha256=sha(output/'toolchain.json'),
                      bounded_sha256=sha(output/'bounded.json'), inputs_sha256=sha(output/'inputs.json'),
                      timing_boundary='Fresh native process from launch through exit including startup, input, computation, output and shutdown. Offline compilation and output verification excluded.')
        atom(output/'full.json', report)
    else:
        plan, records, report = (json.loads((output/name).read_text()) for name in ['toolchain.json','inputs.json','full.json'])
        assert report['controller_sha256'] == sha(__file__)
        for k in ['toolchain','bounded','inputs']:
            assert report[k+'_sha256'] == sha(output/(k+'.json'))
        assert report['status'] == 'RUNNING'
    if args.prepare_only:
        print('Prepared binaries and validated inputs. Use --resume on AC power.', flush=True)
        return
    if args.preflight:
        assert not report['cases']
    if not report['cases']:
        report['started_utc'] = now()
    for row in records.values():
        assert sha(row['stdout']['path']) == row['stdout']['sha256']
    for variant in VARIANTS:
        for trial in (1,2,3):
            for b in (ORDER[::-1] if trial == 2 else ORDER):
                if variant == 'author' and b not in AUTHOR:
                    continue
                name = variant+'-'+b
                p = plan['profiles'][name]
                if any(r['profile'] == name and r['trial'] == trial and r['valid'] for r in report['cases']):
                    continue
                assert sha(build/name) == p['binary_sha256'] and sha(ROOT/p['source']) == p['source_sha256']
                cmd = [build/name] + ([] if b in INPUTS else [str(FULL[b][0])])
                stdin = records[INPUTS[b]]['stdout']['path'] if b in INPUTS else '/dev/null'
                if args.preflight and trial > 1:
                    continue
                before = dict(power=inspect('pmset', '-g', 'batt')) if args.preflight else idle()
                print('running', name, trial, flush=True)
                row = one(cmd, stdin, build/('preflight' if args.preflight else 'full')/name/str(trial), 3600)
                after = dict(power=inspect('pmset', '-g', 'batt')) if args.preflight else idle()
                out = row['stdout']
                valid = row['exit_code'] == 0 and not row['stderr']['bytes'] and not row['timed_out']
                if b == 'nbody':
                    valid &= energy_output(Path(out['path']).read_bytes(), b'-0.169075164\n-0.169059907\n')
                    row['energy'] = Path(out['path']).read_text()
                else:
                    valid &= (out['bytes'],out['sha256']) == FULL[b][1:]
                row.update(profile=name, trial=trial, valid=valid, environment_before=before, environment_after=after)
                report['cases'].append(row)
                if not valid:
                    report['status'] = 'FAILED'
                values = [r['elapsed_seconds'] for r in report['cases'] if r['profile'] == name and r['valid']]
                if len(values) == 3:
                    report['results'][name] = dict(samples_seconds=values, median_seconds=statistics.median(values))
                atom(output/('preflight.json' if args.preflight else 'full.json'), report)
                print(name, trial, row['elapsed_seconds'], valid, flush=True)
                assert valid, row
                if out['bytes'] > 1_000_000:
                    Path(out['path']).unlink()
    if args.preflight:
        assert len(report['cases']) == 25
        report.update(status='CORRECTNESS_ONLY', finished_utc=now())
        atom(output/'preflight.json', report)
        return
    assert len(report['cases']) == 75 and len(report['results']) == 25
    report.update(status='PASSED', finished_utc=now())
    atom(output/'full.json', report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiler', required=True, type=Path)
    parser.add_argument('--upstream', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--resume', action='store_true')
    mode.add_argument('--preflight', action='store_true', help='Check each full output once, excluded from rankings.')
    mode.add_argument('--prepare-only', action='store_true', help='Only build and check correctness, no published timings.')
    args = parser.parse_args()
    args.compiler = args.compiler.resolve()
    args.upstream = args.upstream.resolve()
    with open('/tmp/mech-clbg-timing.lock', 'a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if not (args.prepare_only or args.preflight):
            idle()
        run(args)
