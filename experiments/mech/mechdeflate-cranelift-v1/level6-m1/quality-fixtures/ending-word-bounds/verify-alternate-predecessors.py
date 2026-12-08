"""Check alternate parses on generated inputs and constructed hash collisions."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory


def cases(directory):
    medium = runpy.run_path(str(directory / 'verify-medium-workers.py'))
    edges = runpy.run_path(str(directory / 'verify-predecessor-edges.py'))
    for length in medium['LENGTHS']:
        for seed in range(9):
            prefix = b'destination-prefix' if seed % 2 else b''
            yield f'{length}-{seed}', medium['generate'](length, seed), prefix, bool(seed % 3)
    for index, (name, data) in enumerate(edges['fixtures']()):
        prefix = b'saved-prefix' if index % 2 else b''
        yield name, data, prefix, bool(index % 3)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('harness', type=Path)
    cli.add_argument('baseline', type=Path)
    cli.add_argument('candidate', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    verify = runpy.run_path(str(args.harness))['verify']
    actors = {'incumbent': args.baseline.resolve(), 'candidate': args.candidate.resolve()}
    results = {}
    with TemporaryDirectory() as directory:
        root = Path(directory)
        source, prefix_file = root / 'data', root / 'prefix'
        for name, data, prefix, reserve in cases(Path(__file__).resolve().parent):
            source.write_bytes(data)
            prefix_file.write_bytes(prefix)
            fixture = {
                'name': name,
                'input': str(source),
                'prefix': str(prefix_file),
                'input_bytes': len(data),
                'input_sha256': sha256(data).hexdigest(),
                'prefix_bytes': len(prefix),
                'capacity': len(prefix) + (len(data) if reserve else 0),
            }
            results[name] = {
                'input_sha256': fixture['input_sha256'],
                'prefix_sha256': sha256(prefix).hexdigest(),
                'capacity': fixture['capacity'],
                'streams': verify(fixture, actors),
            }
    pins = {name: sha256(binary.read_bytes()).hexdigest() for name, binary in actors.items()}
    args.output.write_text(json.dumps({'actors': pins, 'checks': results}, indent=2) + '\n')
    changed = sum(row['streams']['incumbent'] != row['streams']['candidate'] for row in results.values())
    print(len(results), 'generated inputs independently decoded with', changed, 'different valid streams.')


if __name__ == '__main__':
    main()
