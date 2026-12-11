"""Rebuild archived kernels and check their identity against the pinned executable on arm64 macOS."""
import json, os, subprocess, sys, tarfile
from hashlib import sha256
from pathlib import Path

bench, compiler, worker, dest = (Path(p).resolve() for p in sys.argv[1:])
here = Path(__file__).resolve().parent
pins = json.loads((here / 'kernel-identities.json').read_bytes())
revision = 'd57e20ce7fed508c0d5be8f3c599bcb0d54d0bf7'
level6 = Path('experiments/mech/mechdeflate-cranelift-v1/level6-m1')
diagnostics = level6 / 'quality-fixtures/silesia-throughput/search-diagnostics'
dest.mkdir()
history = dest / 'history'
history.mkdir()

def fetch(rel, target, expected=None):
    data = subprocess.check_output(['git', '-C', bench, 'show', f'{revision}:{rel}'])
    if expected is not None:
        assert sha256(data).hexdigest() == expected, rel
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_bytes(data)
    return target

for name, archive in [('probe-envelopes', 'inputs'), ('parser-spill-attribution', 'replay-inputs'),
                      ('search-refill-followups', 'native-inputs'), ('search-limit-cache', 'native-inputs')]:
    bundle = fetch(diagnostics / name / (archive + '.tar.gz'), history / (name + '.tar.gz'),
                   pins['input_archives_sha256'][name])
    with tarfile.open(bundle) as tar:
        for item in tar:
            if not item.isfile():
                continue
            if name == 'probe-envelopes' or (name == 'parser-spill-attribution' and item.name in
                                              ['replay/src/main.rs','replay/Cargo.toml','replay/Cargo.lock']):
                tar.extract(item, history / name, filter='data')
support = fetch(diagnostics / 'token-packets/rebuild-inputs.tar.gz', dest / 'support.tar.gz', pins['support_sha256'])
fetch(level6 / 'final-parallel/pins.json', dest / 'pins.json')
assert sha256(worker.read_bytes()).hexdigest() == pins['worker_sha256']
crate = history / 'parser-spill-attribution/replay'
toml = crate / 'Cargo.toml'
toml.write_text(toml.read_text().replace('../../../../compiler/vendor/', str(compiler / 'vendor') + '/'))
env = dict(os.environ, CARGO_PROFILE_DEV_DEBUG='0', CARGO_TARGET_DIR=str(crate / 'target'))
subprocess.run(['cargo', '+nightly-2026-03-03', 'build', '--offline', '--locked', '-j', '4',
                '--bin', 'mech-checked-region-replay'], check=True, cwd=crate, env=env)
out = dest / 'result'
subprocess.run([sys.executable, '-B', here / 'kernels.py', history, dest, worker, support, out], check=True)
observed = json.loads((out / 'kernel-identities.json').read_bytes())
# A relocated host tool can have different path metadata. Compare the generated code itself.
for key in pins.keys() - {'emitter_sha256'}:
    assert observed[key] == pins[key], key
print('All historical kernel identities match.')
