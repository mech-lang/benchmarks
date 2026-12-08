"""Check shallow lookup sizes, stream validity, and destination prefixes."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('corpus', type=Path)
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    modes = ('wide3', 'paired3', 'anchors', 'anchors-one')
    actors = {'libdeflate': lab / 'libdeflate',
              'absorbed': root / 'prefix-length-edges/coalesce-absorb/worker',
              **{name: stage / name / 'worker' for name in modes}}
    evidence = lab.parent / 'benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1'
    verify = run_path(str(evidence / 'fixture-parity/measure.py'))['verify']
    manifest = (args.corpus / 'corpus.json').read_bytes()
    corpus_sha = sha256(manifest).hexdigest()
    expected = json.loads((root / 'prefix-length-edges/retokenization-sizes.json').read_text())
    assert corpus_sha == expected['corpus_sha256']
    prefix = stage / 'coverage-empty-prefix'
    prefix.write_bytes(b'')
    records = {}
    for name, record in json.loads(manifest)['files'].items():
        case = {'name': name, 'input': str(args.corpus / name), 'prefix': str(prefix),
                'prefix_bytes': 0, 'capacity': 0, 'input_bytes': record['bytes'], 'input_sha256': record['sha256']}
        rows = verify(case, actors)
        assert rows['libdeflate'] == expected['streams'][name]['pinned']
        assert rows['absorbed'] == expected['streams'][name]['absorbed']
        records[name] = rows
        print(name, {role: row['bytes'] for role, row in rows.items()}, flush=True)
    output = {
        'corpus_sha256': corpus_sha,
        'workers': {role: sha256(path.read_bytes()).hexdigest() for role, path in actors.items()},
        'streams': records,
    }
    totals = {role: sum(entry[role]['bytes'] for entry in records.values()) for role in actors}
    output['totals'] = totals
    (stage / 'coverage.json').write_text(json.dumps(output, indent=2) + '\n')
    print(totals, flush=True)


if __name__ == '__main__':
    main()
