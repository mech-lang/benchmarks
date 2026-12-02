python3 - <<'PY'
import hashlib
import subprocess
old = '68d0587c9f1ddea917434184f8b328cc084f8fc4'
candidate = '99e5347ae6eab6300f00c680d6de67b5304cb7a2'
def git(*args):
    return subprocess.check_output(['git', *args])
paths = git('diff', '--name-only', old, candidate).decode().splitlines()
paths.remove('docs/design/native-compact-bounded-iteration-review.md')
assert len(paths) == 4 and all(p.endswith('.rs') for p in paths), paths
for path in paths:
    before = git('show', old + ':' + path)
    after = git('show', candidate + ':' + path)
    normalized = subprocess.check_output([
        'rustfmt', '+nightly-2026-03-03', '--edition', '2024',
        '--config', 'skip_children=true', '--emit', 'stdout',
    ], input=before)
    assert normalized == after, path
    print(hashlib.sha256(after).hexdigest(), path)
print('All four Rust files equal the output of the pinned formatter on the previously tested source.')
head = 'e9238651acb39819f7c8a598bab86e39fafb57cb'
drivers = {'compact_checked_driver.rs', 'compact_checked_invocation.rs', 'compact_checked_iteration.rs', 'compact_checked_iteration_driver.rs', 'compact_linked_host.rs'}
changed = git('diff', '--name-only', candidate, head).decode().splitlines()
assert sorted(changed) == sorted('hosts/gpu/tests/support/' + f for f in drivers), changed
print('The final revision changes only the five linked-host test files after formatting.')
for path in changed:
    print(path)

PY
