"""Account for literal, length, distance, and header bits in measured streams."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import zlib


FIELDS = ('input', 'bits', 'header', 'literals', 'length_codes', 'length_extra',
          'distance_codes', 'distance_extra', 'literal_count', 'match_count', 'stored')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('corpus', type=Path)
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    source = stage.parent / 'prefix-length-edges/retokenization-sizes.json'
    expected = json.loads(source.read_text())
    manifest = (args.corpus / 'corpus.json').read_bytes()
    corpus_sha = sha256(manifest).hexdigest()
    assert corpus_sha == expected['corpus_sha256']
    files = json.loads(manifest)['files']
    workers = {role: stage / f'bits-{name}/worker' for role, name in
               (('pinned', 'pinned'), ('original', 'shallow'), ('absorbed', 'absorbed'))}
    prefix = stage / 'bits-empty-prefix'
    prefix.write_bytes(b'')
    results = {}
    for file, pin in files.items():
        path = args.corpus / file
        data = path.read_bytes()
        assert len(data) == pin['bytes'] and sha256(data).hexdigest() == pin['sha256']
        rows = {}
        for role, worker in workers.items():
            trial = run([worker, path, prefix, '0', '--verify'], capture_output=True, check=True)
            output = trial.stdout
            assert zlib.decompress(output, -15) == data
            assert {'bytes': len(output), 'sha256': sha256(output).hexdigest()} == expected['streams'][file][role]
            blocks = []
            totals = Counter()
            for line in trial.stderr.decode().splitlines():
                if not line.startswith('coded-bits '):
                    continue
                values = [int(value) for value in line.split()[1:]]
                assert len(values) == len(FIELDS)
                row = dict(zip(FIELDS, values))
                assert row['bits'] == sum(row[field] for field in FIELDS[2:8])
                blocks.append(row)
                totals.update(row)
            assert totals['input'] == len(data)
            assert 0 <= len(output) * 8 - totals['bits'] <= 7
            rows[role] = {'blocks': blocks, 'totals': dict(totals), 'bytes': len(output)}
        results[file] = rows
        del data
        print(file, {role: row['bytes'] for role, row in rows.items()}, flush=True)
    summary = {}
    for role in workers:
        total = Counter()
        for record in results.values():
            total.update(record[role]['totals'])
        summary[role] = dict(total)
    record = {
        'corpus_sha256': corpus_sha,
        'instrumented_workers': {role: sha256(worker.read_bytes()).hexdigest() for role, worker in workers.items()},
        'totals': summary, 'per_file': results,
    }
    (stage / 'bit-accounting.json').write_text(json.dumps(record, indent=2) + '\n')
    for role, row in summary.items():
        print(role, row, flush=True)


if __name__ == '__main__':
    main()
