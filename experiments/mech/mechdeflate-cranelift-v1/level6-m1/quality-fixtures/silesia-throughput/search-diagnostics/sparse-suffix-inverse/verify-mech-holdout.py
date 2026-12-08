"""Verify inverse-proof Mech outputs on every Silesia file."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('corpus', type=Path)
    cli.add_argument('candidates', nargs='+')
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    evidence = lab.parent / 'benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1'
    verify = run_path(str(evidence / 'fixture-parity/measure.py'))['verify']
    manifest = (args.corpus / 'corpus.json').read_bytes()
    corpus_sha = sha256(manifest).hexdigest()
    archive = json.loads((stage / 'streams-inverse-inverse-dense.json').read_text())
    assert corpus_sha == archive['corpus_sha256']
    prefix = stage / 'mech-verify-prefix'
    prefix.write_bytes(b'')
    actors = {name: stage / name / 'worker' for name in args.candidates}
    checks = {}
    for name, entry in json.loads(manifest)['files'].items():
        case = {'name': name, 'input': str(args.corpus / name), 'prefix': str(prefix),
                'prefix_bytes': 0, 'capacity': 0, 'input_bytes': entry['bytes'], 'input_sha256': entry['sha256']}
        checks[name] = verify(case, actors)
        assert all(row == archive['streams']['silesia'][name]['pinned'] for row in checks[name].values())
    assert len(checks) == 12
    result = {'corpus_sha256': corpus_sha, 'files': checks,
              'workers': {name: sha256(path.read_bytes()).hexdigest() for name, path in actors.items()}}
    (stage / 'mech-holdout-verified.json').write_text(json.dumps(result, indent=2) + '\n')
    print(f'Verified 12 Silesia streams and destination prefixes for {len(actors)} Mech workers.')


if __name__ == '__main__':
    main()
