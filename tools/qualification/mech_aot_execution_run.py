"""Measure compiled entry-to-output time separately from process launch."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import statistics
import tempfile

from lean_run import FULL, STDIN_BENCHES, atom, now, sha
from native_process import one
from mech_aot_run import preflight


def measure(build, probes, validation, inputs, output, samples, benchmarks=None):
    plan = json.loads((build / 'build.json').read_text())
    probe_plan = json.loads((probes / 'probes.json').read_text())
    checked = json.loads(validation.read_text())
    expected = {r['benchmark']: r for r in checked['runs'] if r['valid']}
    if (output.exists() or samples < 1 or set(expected) != set(FULL)
            or plan['compiler_revision'] != checked['revision']
            or probe_plan['compiler_revision'] != checked['revision']
            or probe_plan['unmodified_build_sha256'] != sha(build / 'build.json')):
        raise ValueError('Expected matching build, probes, validation and a new output path')
    for label, digest in checked['input_pins'].items():
        if sha(inputs / label / 'stdout.bin') != digest:
            raise ValueError(f'Input hash mismatch: {label}')
    data = dict(schema='native-compiled-execution-observations.v1', language='mech',
                status='PROVISIONAL', chart_admission=False, completed=False,
                started_utc=now(), revision=plan['compiler_revision'],
                build_sha256=sha(build / 'build.json'), probe_plan_sha256=sha(probes / 'probes.json'),
                input_pins=checked['input_pins'], corpus_sha256=checked['corpus_sha256'],
                trials_requested=samples, power=preflight(), runs=[])
    benchmarks = list(FULL) if benchmarks is None else benchmarks
    with tempfile.TemporaryDirectory() as tmp:
        for trial in range(1, samples + 1):
            for b in (benchmarks if trial % 2 else list(reversed(benchmarks))):
                p = probe_plan['programs'][b]
                app = probes / b / 'app'
                if sha(app) != p['binary_sha256'] or preflight() != data['power']:
                    raise RuntimeError('Binary or power source changed')
                args = [] if b in STDIN_BENCHES else [str(FULL[b][0])]
                if b == 'mandelbrot':
                    args.append('8')
                label = 'regex' if b == 'regexredux' else 'large' if b in STDIN_BENCHES else None
                stdin = inputs / label / 'stdout.bin' if label else Path('/dev/null')
                r = one([app, *args], stdin, Path(tmp) / f'{trial}-{b}', 120,
                        environment=expected[b]['environment'])
                stdout = Path(r['stdout'].pop('path'))
                stderr = Path(r['stderr'].pop('path'))
                match = re.fullmatch(rb'MECH_AOT_EXECUTION_SECONDS ([0-9]+\.[0-9]+)\n', stderr.read_bytes())
                if (r['exit_code'] or r['timed_out'] or not match
                        or r['stdout'] != expected[b]['stdout'] or preflight() != data['power']):
                    raise RuntimeError(f'Execution or complete output check failed: {b}')
                execution = float(match[1])
                if not 0 < execution <= r['elapsed_seconds']:
                    raise RuntimeError(f'Invalid timing boundary: {b}')
                stdout.unlink()
                r.pop('pid')
                r.update(benchmark=b, language='mech', trial=trial, valid=True,
                         execution_seconds=execution, measurement_boundary=p['measurement_boundary'],
                         source_sha256=p['source_sha256'], binary_sha256=p['binary_sha256'],
                         object_sha256=p['object_sha256'], host_source_sha256=p['host_source_sha256'],
                         environment=expected[b]['environment'])
                r['command'] = [f'$PROBES/{b}/app', *args]
                r['stdin'] = '$INPUT/' + label if label else '/dev/null'
                data['runs'].append(r)
                atom(output, data)
                print(trial, b, f'{execution:.9f}', flush=True)
    data.update(completed=True, finished_utc=now())
    atom(output, data)
    for b in sorted(benchmarks):
        print(b, statistics.median(r['execution_seconds'] for r in data['runs'] if r['benchmark'] == b))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['build', 'probes', 'validation', 'inputs', 'output']:
        parser.add_argument(name, type=Path)
    parser.add_argument('--samples', type=int, default=8)
    parser.add_argument('--benchmarks', nargs='+', choices=FULL)
    args = parser.parse_args()
    with open('/tmp/mech-clbg-timing.lock', 'a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        measure(args.build.resolve(), args.probes.resolve(), args.validation.resolve(),
                args.inputs.resolve(), args.output.resolve(), args.samples, args.benchmarks)
