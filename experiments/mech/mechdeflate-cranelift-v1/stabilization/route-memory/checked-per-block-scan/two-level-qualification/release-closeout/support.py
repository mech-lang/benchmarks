"""Strict receipt I/O and paths shared by replay and offline checks."""
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
Q = HERE.parent
BASE = Q.parents[3]
DRIVERS = Q.parent / 'public-drivers'
L6 = BASE / 'level6-m1'
FINAL = L6 / 'final-parallel'
TOKEN = L6 / 'quality-fixtures/silesia-throughput/search-diagnostics/token-packets'
MEASURE = L6 / 'fixture-parity/measure.py'
SLICE = Q / 'header-resource-slice-a9e83d2'
V8 = BASE / 'stabilization/route-memory/checked-byte-table-reduction'
AUX = HERE / 'replay-support'
HIST = AUX / 'historical'
SILESIA = BASE.parent / 'mechdeflate-silesia-v1'
REVIEW = Q / 'compact-prepared-match-groups/prefetch-and-four-record-tally-m1'
MECH_PIN = 'f59ed5bab4a6aa7772cf61d42ea0f1008f548de1'
BENCH_PIN = '9307d6d760ae71c9b40c8ddc13151fb3188781dc'
PEER = '92e6a0db9fa848d742f9eb286c92afc60f2c3dda'
PHASES = ('build', 'compiler-checks', 'functional', 'smoke', 'performance', 'verify')
NAMES = ('mech', 'bench', 'package', 'relocated', 'level6', 'fixtures', 'historical', 'corpus', 'run')
UNIT = 'cargo +nightly-2026-03-03 test --locked --offline -p mech-gpu --lib --no-default-features --features canonical-native-program grouped_histogram'
AUDIT_UNIT = (UNIT.removesuffix('grouped_histogram') + '-- --test-threads=1 fixed_transform private_page '
              'sliding_history sliding_match_groups prefix_mask sliding_product production_reads '
              'production_writer indexed_history owner_registry')
BUILD = ['cargo', '+nightly-2026-03-03', 'rustc', '--release', '--locked', '--offline', '-p',
         'mech', '--no-default-features', '--features', 'full_compiler,cranelift_build',
         '--bin', 'mech', '--message-format=json']
for crate in ('mech-math', 'mech-gpu'):
    for setting in ('opt-level=1', 'codegen-units=64'):
        BUILD.extend(['--config', f'profile.release.package.{crate}.{setting}'])
BUILD.extend(['--', '-C', 'strip=none', '-C', 'link-arg=-Wl,-S'])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(actual, expected, label):
    if actual != expected or type(actual) != type(expected):
        raise ValueError(f'{label} differs: {str(actual)[:160]} vs {str(expected)[:160]}')


def positive(n):
    require(type(n) in (int, float) and math.isfinite(n) and n > 0, f'invalid timing {n}')


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate JSON key')
    return result


def loads(data):
    def invalid(n):
        raise ValueError(f'nonfinite JSON {n}')
    return json.loads(data, object_pairs_hook=unique, parse_constant=invalid)


def read(path):
    return loads(gzip.decompress(path.read_bytes()) if path.suffix == '.gz' else path.read_bytes())


def write(path, data):
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False) as tmp:
        json.dump(data, tmp, indent=2, allow_nan=False)
        tmp.write('\n')
    os.replace(tmp.name, path)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def checked(path, digest):
    same(sha(path), digest, str(path))
    return path


def blob(data):
    return hashlib.sha256(data).hexdigest()


def files(folder):
    return {str(f.relative_to(folder)): sha(f) for f in sorted(folder.rglob('*')) if f.is_file()}


def output(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def git(folder, *args):
    return output('git', '-C', folder, *args)


def revision(folder):
    return git(folder, 'rev-parse', 'HEAD', 'HEAD^{tree}').split()


def retained(path):
    # Even paired JSON changes cannot replace historical trust roots.
    name = path.resolve().relative_to(BASE.parents[2])
    oid = git(BASE, 'rev-parse', f'{BENCH_PIN}:{name}')
    same(git(BASE, 'hash-object', '--no-filters', str(path)), oid, str(name))
    return sha(path)


def module(path):
    # Legacy modules use assertions. Keep them enabled even from python -O.
    scope = {'__file__': str(path), '__name__': path.stem}
    exec(compile(path.read_bytes(), str(path), 'exec', optimize=0), scope)
    return scope


def tree_hash(records):
    return blob(json.dumps(records, sort_keys=True, allow_nan=False).encode())


def inventory(rows, key, expected):
    index = {r[key]: r for r in rows}
    same(len(index), len(rows), 'duplicate cases')
    same(len(index), expected, 'case count')
    return index
