"""Verify and compare compression sizes for the coalescing diagnostic."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('corpus', type=Path)
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    lab = stage.parent.parent
    evidence = lab.parent / 'benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1'
    verify = run_path(str(evidence / 'fixture-parity/measure.py'))['verify']
    actors = {'pinned': lab / 'libdeflate',
              'original': stage.parent / 'direct-prefixes-reference-4-4/worker',
              'coalesced': stage / 'coalesce-r1/worker',
              'absorbed': stage / 'coalesce-absorb/worker'}
    manifest = (args.corpus / 'corpus.json').read_bytes()
    pin = sha256(manifest).hexdigest()
    assert pin == '43a4bd756c15eb336f7adba9d0b3a3764efbc8d3cd6ab91d505f3827a03aad67'
    inputs = json.loads(manifest)['files']
    assert len(inputs) == 12
    prefix = stage / 'empty-prefix'
    prefix.write_bytes(b'')
    streams = {}
    for name, entry in inputs.items():
        case = {'name': name, 'input': str(args.corpus / name), 'prefix': str(prefix),
                'prefix_bytes': 0, 'capacity': 0, 'input_bytes': entry['bytes'], 'input_sha256': entry['sha256']}
        streams[name] = verify(case, actors)
        print(name, {role: item['bytes'] for role, item in streams[name].items()}, flush=True)
    identities = {role: sha256(worker.read_bytes()).hexdigest() for role, worker in actors.items()}
    sizes = {role: sum(record[role]['bytes'] for record in streams.values()) for role in actors}
    assert sizes['pinned'] == 67_509_984
    assert sizes['original'] == 68_446_525
    record = {'corpus_sha256': pin, 'actor_sha256': identities, 'streams': streams, 'totals': sizes}
    (stage / 'retokenization-sizes.json').write_text(json.dumps(record, indent=2) + '\n')
    print(sizes, flush=True)


if __name__ == '__main__':
    main()
