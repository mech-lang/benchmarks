"""Run CFAL N-body CPU implementations locally with a common numerical check."""
import argparse
import ctypes as ct
import json
import math
import os
import platform
import re
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from run import ROOT, digest, file_digest
from upstream import PROGRAMS, study_nbody, nbody_result, compile_reference

CASES = {1000: 100000, 10000: 1000, 100000: 10}
ARCHIVE = ROOT / 'results/apple-m1-qualification'


def dace(library, data, n, steps):
    # DaCe's exported C ABI, verified against the header in the build directory.
    # Its allocation sizes depend on N. Use a new state for every input.
    lib = ct.CDLL(str(library))
    init = lib.__dace_init_matched_nbody_dace_cpu
    init.argtypes = [ct.c_int, ct.c_int]
    init.restype = ct.c_void_p
    stop = lib.__dace_exit_matched_nbody_dace_cpu
    stop.argtypes = [ct.c_void_p]
    stop.restype = ct.c_int
    run = lib.__program_matched_nbody_dace_cpu
    run.argtypes = [ct.c_void_p, ct.POINTER(ct.c_double), ct.POINTER(ct.c_double),
                    ct.c_int, ct.c_double, ct.c_int]
    run.restype = None
    p = data['P']['values']
    position = (ct.c_double * (4*n))(*(p[::3] + p[1::3] + p[2::3] + data['M']['values']))
    velocity = (ct.c_double * (3*n))()
    state = init(n, steps)
    if not state:
        raise ValueError("DaCe init failed")
    try:
        start = time.perf_counter()
        run(state, position, velocity, n, data['delta'], steps)
        elapsed = time.perf_counter() - start
        result = [position[k*n+i] for i in range(n) for k in range(3)]
    finally:
        if stop(state):
            raise ValueError('DaCe exit failed')
    return elapsed, result


def command(lang, binary, n, steps, workers, timeout):
    if lang == 'apl':
        source = (ROOT / 'm1/nbody-gnu.apl').read_text()
        with tempfile.TemporaryDirectory() as cwd:
            path = Path(cwd) / 'job.apl'
            path.write_text(f'N←{n} ⋄ K←{steps}\n' + source)
            proc = subprocess.run([binary, '--script', '--noSV', '--OFF', '-f', path],
                                  text=True, capture_output=True, timeout=timeout, cwd=cwd)
            if proc.returncode or proc.stderr.strip():
                raise ValueError(f'GNU APL {proc.returncode} {proc.stderr[-300:]}')
            usec, *data = proc.stdout.split()
            return int(usec) / 1e6, list(map(float, data))
    args = [str(binary), str(n), str(steps)]
    env = dict(os.environ, SAC_PARALLEL=str(workers),
               ACCELERATE_LLVM_NATIVE_THREADS=str(workers), ACCELERATE_FLAGS='-fno-fast-math')
    if lang == 'accelerate':
        args += ['+RTS', f'-N{workers}', '-RTS']
    proc = subprocess.run(args, env=env, text=True, capture_output=True, timeout=timeout)
    if proc.returncode:
        raise ValueError(f"worker exit {proc.returncode} {proc.stderr[-600:]}")
    match = re.search(r'^elapsed (\S+) s$', proc.stderr, re.M)
    if not match:
        raise ValueError(f"missing time in seconds {proc.stderr[-400:]}")
    return float(match[1]), [float(x) for x in proc.stdout.split()]


def validate(actual, reference, steps):
    if len(reference) != len(actual) or not all(map(math.isfinite, actual)):
        raise ValueError('invalid result length or nonfinite cell')
    tol = 0 if steps < 2 else 1e-12
    for i, (x, y) in enumerate(zip(actual, reference)):
        if not math.isclose(x, y, rel_tol=tol, abs_tol=tol):
            raise ValueError(f'coordinate {i} got {x!r}, expected {y!r}')
    return max(abs(x-y) for x, y in zip(actual, reference))


def trial(args, exe, n, steps, full):
    case = study_nbody(exe, n, steps)
    inputs = case.inputs
    fingerprint = digest(json.dumps(inputs, sort_keys=True).encode())
    row = dict(n=n, steps=steps, input_sha256=fingerprint, full=full)
    if full:
        saved = json.loads((ARCHIVE / f'dest-{n}.json').read_text())
        if (saved['input_sha256'] != fingerprint or saved['steps'] != steps
                or saved['futhark_sha256'] != PROGRAMS['nbody'][1]):
            raise ValueError("mismatched input or reference")
        ref = saved['reference_output_sha256']
    try:
        if args.language == 'dace':
            elapsed, result = dace(args.binary, inputs, n, steps)
        else:
            elapsed, result = command(args.language, args.binary, n, steps, args.workers, args.timeout)
        if len(result) != 3*n or not math.isfinite(elapsed) or elapsed < 0:
            raise ValueError('malformed output or invalid duration')
        row.update(cells=len(result), output_sha256=digest(json.dumps(result, allow_nan=False).encode()))
        if full and row['output_sha256'] == ref:
            error = 0.0
        else:
            expected, _ = nbody_result(exe, inputs)
            computed = digest(json.dumps(expected, allow_nan=False).encode())
            if full and computed != ref:
                raise ValueError('independent Futhark output differs from archive')
            ref = computed
            error = validate(result, expected, steps)
        if elapsed <= 0 and steps:
            raise ValueError('non-positive duration')
        row.update(status='passed', reference_output_sha256=ref, max_abs_error=error)
        if steps:
            row['seconds'] = elapsed
    except (ValueError, subprocess.TimeoutExpired) as e:
        row.update(status='failed', error=str(e))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('language', choices=('dace', 'sac', 'accelerate', 'apl'))
    parser.add_argument('--binary', required=True, type=Path)
    parser.add_argument('--cfal', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--timeout', type=int, default=900)
    parser.add_argument('--full', nargs='+', type=int, choices=CASES)
    parser.add_argument('--controls', type=int, default=1, help='1,000 bodies for three steps')
    args = parser.parse_args()
    if args.workers <= 0 or args.controls < 1:
        parser.error('positive number of workers and controls required')
    if args.language == 'apl' and args.workers != 1:
        parser.error('the GNU APL port uses one interpreter worker')
    args.binary = args.binary.resolve(strict=True)
    os.environ.update(OMP_NUM_THREADS=str(args.workers), OMP_DYNAMIC='FALSE')
    report = dict(language=args.language, system=platform.platform(), workers=args.workers,
                  started_utc=datetime.now(timezone.utc).isoformat(), binary_sha256=file_digest(args.binary),
                  reference_sha256=PROGRAMS['nbody'][1], runs=[])
    with tempfile.TemporaryDirectory() as work:
        exe = compile_reference(args.cfal.resolve(), 'nbody', Path(work))
        # Exercise both the generator and a nontrivial advance before large calls.
        runs = [(1000, 0, False)] + [(1000, 3, False)] * args.controls
        runs += [(n, CASES[n], True) for n in args.full or []]
        for n, steps, full in runs:
            result = trial(args, exe, n, steps, full)
            print(args.language, n, steps, result['status'], result.get('seconds'),
                  result.get('max_abs_error'), result.get('error', ''), flush=True)
            report['runs'].append(result)
            args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
            if result['status'] != 'passed':
                raise SystemExit(1)


if __name__ == '__main__':
    main()
