"""Check a complete native Mech build and record serial, unranked process samples."""
import argparse
import fcntl
import json
from pathlib import Path
import statistics
import subprocess
import tempfile

from lean_run import CORPUS, FULL, STDIN_BENCHES, atom, energy_output, sha
from native_process import one
from lean_run import now
from native_policy import check_recipe
from mech_aot_build import COMPACT, SHORT, VERSIONS, source_path

SETTINGS = {
    'regexredux': {'MECH_SEQUENCE_ASYNC': '1', 'MECH_SEQUENCE_BUFFER_REUSE': '1'},
    'revcomp': {'MECH_SEQUENCE_BUFFER_REUSE': '1', 'MECH_SEQUENCE_PARTITIONS': '8'},
    'knucleotide': {'MECH_SEQUENCE_PARTITIONS': '8'},
    'spectralnorm': {'MECH_SEQUENCE_PARTITIONS': '8', 'MECH_ARRAY_GRAIN': '4'},
}
PINS = {
    'large': FULL['fasta'][2],
    'regex': '97197f5957a12f8a859ba7edff6d97994daa18afacd77db21fa68c6f2e447e38',
}
BUSY = {'cargo', 'rustc', 'cc', 'clang', 'clang++', 'cc1', 'ld', 'swiftc',
        'mech-native-source', 'mech-native-f64', 'mech-native-map',
        'hyperfine', 'roc', 'clx', 'julia', 'lua', 'blood', 'blood-dev'}


def inspect(*args):
    return subprocess.check_output(args, text=True).strip()


def preflight():
    jobs = {Path(s.strip()).name for s in inspect('/bin/ps', '-axo', 'comm').splitlines()}
    if jobs & BUSY:
        raise RuntimeError(f'Other builds or benchmarks active: {sorted(jobs & BUSY)}')
    return inspect('/usr/bin/pmset', '-g', 'batt').splitlines()[0]


def measure(build, output, samples, input_dir):
    plan = json.loads((build / 'build.json').read_text())
    revision = plan['compiler_revision']
    snapshot = next((k for k, v in VERSIONS.items() if v[0] == revision), None)
    variant = plan.get('variant')
    workloads = list({None: FULL, 'compact': COMPACT, 'short': SHORT}[variant])
    if (snapshot is None or snapshot < '20261222-03' or set(plan['programs']) != set(workloads)
            or output.exists() or samples < 1):
        raise ValueError('Expected a complete matching build, new output path and positive sample count')
    manifest = CORPUS / 'manifest.json'
    cases = json.loads(manifest.read_text())['cases']
    data = dict(schema='native-process-observations.v1', language='mech',
                status='PROVISIONAL', chart_admission=False, revision=revision,
                hardware=inspect('sysctl', '-n', 'machdep.cpu.brand_string'),
                system=inspect('sw_vers'), power=preflight(), settings=inspect('pmset', '-g', 'custom'),
                corpus_sha256=sha(manifest), input_pins=PINS, runs=[], bounded=[])
    data['power_samples'] = []
    data['build_sha256'] = sha(build / 'build.json')
    if 'Apple M3' not in data['hardware']:
        raise RuntimeError('Expected Apple M3')
    if (data['power'] != "Now drawing from 'AC Power'"
                    or 'lowpowermode0' not in ''.join(data['settings'].partition('AC Power:')[2].split())):
        raise RuntimeError('Native qualification requires AC power with Low Power Mode off')
    for b, p in plan['programs'].items():
        obj = build / b / 'main.o'
        if not obj.exists():
            obj, = (build / b).glob('mech-*.o')
        if sha(obj) != p['object_sha256']:
            raise ValueError(f'Wrong object for {b}')
        check_recipe(b, p, obj)
        if sha(source_path(snapshot, b, variant)) != p['source_sha256']:
            raise ValueError(f'Wrong source for {b}')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        def execute(b, n, stdin, name):
            app = build / b / 'app'
            binary = plan['programs'][b]['binary_sha256']
            if sha(app) != binary or preflight() != data['power']:
                raise RuntimeError('Binary or power source changed')
            args = [] if b in STDIN_BENCHES else [str(n)]
            if b == 'mandelbrot':
                args.append('8')
            env = SETTINGS.get(b, {})
            if snapshot >= '20261222-05' and b == 'revcomp':
                env = {**env, 'MECH_RECORD_READ_AHEAD': '1'}
            if snapshot == '20261223-01' and b == 'spectralnorm':
                env = {**env, 'MECH_ARRAY_GRAIN': '22'}
            if snapshot == '20261223-02' and b == 'spectralnorm':
                env = {**env, 'MECH_ARRAY_GRAIN': '12'}
            if snapshot >= '20261223-03' and b == 'spectralnorm':
                env = {**env, 'MECH_ARRAY_GRAIN': '128'}
            r = one([app, *args], stdin, root / name, 60, environment=env)
            if r['timed_out'] or preflight() != data['power']:
                raise RuntimeError(f'Interrupted during {name}')
            r['command'][0] = f'$BUILD/{b}/app'
            r.pop('pid')
            r.update(benchmark=b, language='mech', binary_sha256=binary,
                     source_sha256=plan['programs'][b]['source_sha256'], environment=env)
            return r

        for c in cases:
            b, name = c['benchmark'], c['case']
            if b not in workloads:
                continue
            r = execute(b, c.get('n'), CORPUS / c['stdin']['path'], f'case-{len(data["bounded"])}')
            raw = Path(r['stdout']['path']).read_bytes()
            if c['expected_exit'] == 'nonzero':
                ok = r['exit_code'] != 0 and r['stderr']['bytes'] > 0
            else:
                expected = (CORPUS / c['expected']['path']).read_bytes()
                ok = (r['exit_code'] == 0 and not r['stderr']['bytes']
                      and (energy_output(raw, expected) if b == 'nbody' else raw == expected))
            if not ok:
                raise RuntimeError(f'Bounded case failed: {b} {name}')
            data['bounded'].append(dict(benchmark=b, case=name, passed=ok, exit=r['exit_code'],
                                        stdout_sha256=r['stdout']['sha256'], binary_sha256=r['binary_sha256']))
        print('Passed', len(data['bounded']), 'bounded cases', flush=True)
        # Existing FASTA inputs and freshly generated ones must satisfy the
        # same corpus hashes. Generation is always outside timed trials.
        inputs = {}
        for label, n in [('large', 25000000), ('regex', 5000000)]:
            if input_dir is None:
                r = execute('fasta', n, '/dev/null', 'input-' + label)
                if r['exit_code'] or r['stderr']['bytes']:
                    raise RuntimeError(f'Failed to produce {label} FASTA input')
                inputs[label] = Path(r['stdout']['path'])
            else:
                inputs[label] = (input_dir / label / 'stdout.bin').resolve()
            if sha(inputs[label]) != PINS[label]:
                raise RuntimeError(f'Wrong {label} FASTA input')
        def sample_power():
            power = preflight()
            settings = inspect('pmset', '-g', 'custom')
            if power != data['power'] or settings != data['settings']:
                raise RuntimeError('Power or configuration changed')
            data['power_samples'].append(dict(at_utc=now(), power=power))

        for trial in range(1, samples + 1):
            for b in (workloads if trial % 2 else reversed(workloads)):
                n, length, digest = FULL[b]
                label = 'regex' if b == 'regexredux' else 'large' if b in STDIN_BENCHES else None
                stdin = inputs[label] if label else '/dev/null'
                sample_power()
                r = execute(b, n, stdin, f'{b}-{trial}')
                sample_power()
                r['object_sha256'] = plan['programs'][b]['object_sha256']
                path = Path(r['stdout'].pop('path'))
                r['stderr'].pop('path')
                r['stdin'] = '$INPUT/' + label if label else '/dev/null'
                if b == 'nbody':
                    # Exact two-line energy output at 50 million turns.
                    length = 26
                    digest = '3e6c9ef9d26cfe312a4cd8e1b81b3f671b88fbce84de543e8c23c206a942504d'
                ok = (r['stdout']['bytes'], r['stdout']['sha256']) == (length, digest)
                if r['exit_code'] or r['stderr']['bytes'] or not ok:
                    raise RuntimeError(f'Full output failed: {b} {trial}')
                path.unlink()
                r.update(valid=True, trial=trial)
                data['runs'].append(r)
                atom(output, data)
                print(trial, b, r['elapsed_seconds'], flush=True)
        data.update(completed=True, trials_requested=samples)
        atom(output, data)
        for b in workloads:
            print(b, statistics.median(r['elapsed_seconds'] for r in data['runs'] if r['benchmark'] == b))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--samples', type=int, default=5)
    parser.add_argument('--input-dir', type=Path, help='Reuse pinned large and regex FASTA input folders')
    args = parser.parse_args()
    with open('/tmp/mech-clbg-timing.lock', 'a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        measure(args.build.resolve(), args.output.resolve(), args.samples, args.input_dir)
