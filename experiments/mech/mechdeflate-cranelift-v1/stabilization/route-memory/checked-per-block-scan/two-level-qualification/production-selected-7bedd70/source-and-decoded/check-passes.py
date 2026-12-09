import argparse
from hashlib import sha256
from pathlib import Path
import json
import subprocess

parser = argparse.ArgumentParser(description='Check the packed-pass certificate in source and decoded plans')
parser.add_argument('source', type=Path)
parser.add_argument('probe', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
out = args.output.resolve()
out.mkdir()
original = args.source.read_text()
before, pass_and_after = original.split('\noptimal-solve-and-select(', 1)
body, after = pass_and_after.split('\noptimal-default-weight(', 1)
cases = [
    ('frozen', None, None),
    ('stalled', 'remaining - 1u64', 'remaining - 0u64'),
    ('zero-allowed', 'improving && (passes != 0u64)', 'improving && (passes != 1u64)'),
    ('setup-reentry', '(replay-literals? | true => 4u64 | false => 0u64)))',
                      '(replay-literals? | true => 4u64 | false => 1u64)))'),
    ('optimizing-replay', 'next-optimizing := start-parse || more',
                          'next-optimizing := (start-parse || more) || restore-saved'),
    ('stale-path', 'next-rebuild, path.nodes, next-model', 'next-rebuild, nodes, next-model'),
    ('stale-model', 'next-rebuild, path.nodes, next-model', 'next-rebuild, path.nodes, model-costs'),
    ('stale-cache', 'next-optimizing, length, cache, cache-end, literal-freqs',
                    'next-optimizing, length, literal-freqs, cache-end, literal-freqs'),
    ('stale-counts', 'passes, tallied.freqs, tallied.codewords',
                     'passes, previous-freqs, tallied.codewords'),
    ('swapped-header', 'reversed, precode.freqs, precode.codewords, precode.items',
                       'reversed, precode.codewords, precode.freqs, precode.items'),
    ('wrong-code-input', 'optimal-build-parse-codes(counted, permutation',
                         'optimal-build-parse-codes(literal-freqs, permutation'),
    ('stale-return', 'optimal-complete-path(path.nodes, next-costs, tallied',
                     'optimal-complete-path(path.nodes, model-costs, tallied'),
    ('stale-validity', 'tallied.codewords, next-optimizing, length',
                       'tallied.codewords, previous-valid, length'),
]
cases.append(('stale-model-return', None, None))
work = out / 'mutations'
work.mkdir(exist_ok=True)
for name, old, new in cases:
    source = body
    if old is not None:
        assert source.count(old) == 1, (name, old, source.count(old))
        source = source.replace(old, new, 1)
    full = before + '\noptimal-solve-and-select(' + source + '\noptimal-default-weight(' + after
    if name == 'stale-model-return':
        old = 'optimal-update-packed-code-prices(next, words, entries, at + 1u64) | false => values)'
        assert full.count(old) == 1
        full = full.replace(old, old.replace('false => values','false => words'), 1)
    assert (full == original) == (name == 'frozen')
    path = work / f'{name}.mec'
    path.write_text(full)
    run = subprocess.run([str(args.probe.resolve()), str(path), '0', '0'], text=True, capture_output=True)
    (work/f'{name}.stderr').write_text(run.stderr)
    assert run.returncode == 0, (name, run.stderr)
    proof_lines = [line for line in run.stdout.splitlines() if line.startswith('proof ')]
    assert len(proof_lines) == 2
    (work/f'{name}.proofs').write_text('\n'.join(proof_lines)+'\n')
    for line, form in zip(proof_lines, ['source','decoded'], strict=True):
        tag, actual_form, raw = line.split(' ',2)
        assert (tag,actual_form) == ('proof',form), line
        parsed = json.loads(raw)
        assert parsed['iteration'] == 30, parsed
        proof = parsed['proof']
        if name == 'frozen':
            assert proof['backedge'] == [2927,2926] and proof['maximum'] == 13, proof
            assert proof['rows']['path_scope'] == 31 and proof['rows']['code_scope'] == 37, proof
            assert len(proof['rows']['invariants']) == 14, proof
        else:
            assert proof is None, (name,proof)
        print(name, form, 'certified' if proof else 'refused', sha256(full.encode()).hexdigest(), flush=True)
