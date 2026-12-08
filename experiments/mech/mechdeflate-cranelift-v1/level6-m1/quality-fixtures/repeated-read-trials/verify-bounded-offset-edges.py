"""Independently decode streams at the admitted predecessor window edges."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory


def main():
    cli = ArgumentParser(__doc__)
    for name in ('harness', 'baseline', 'candidate', 'output'):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    here = Path(__file__).resolve().parent
    generate = runpy.run_path(str(here / 'verify-medium-workers.py'))['generate']
    verify = runpy.run_path(str(args.harness))['verify']
    actors = {'baseline': args.baseline.resolve(), 'candidate': args.candidate.resolve()}
    cases = {}
    with TemporaryDirectory() as directory:
        root = Path(directory)
        data_file = root / 'source'
        prefix_file = root / 'prefix'
        for epoch_base in (0, 32768, 65536):
            for difference in (-1, 0, 1):
                length = epoch_base + 65608 + difference
                for seed in (0, 4, 7):
                    name = f'{length}-{seed}'
                    source = generate(length, seed)
                    prefix = b'prior destination bytes' if seed else b''
                    data_file.write_bytes(source)
                    prefix_file.write_bytes(prefix)
                    input_hash = sha256(source).hexdigest()
                    streams = verify({
                        'name': name,
                        'input': str(data_file),
                        'prefix': str(prefix_file),
                        'input_bytes': length,
                        'input_sha256': input_hash,
                        'prefix_bytes': len(prefix),
                        'capacity': len(prefix) + (length if seed == 4 else 0),
                    }, actors)
                    assert streams['baseline'] == streams['candidate'], (name, streams)
                    cases[name] = {'input_sha256': input_hash, 'stream': streams['candidate']}
    workers = {name: sha256(path.read_bytes()).hexdigest() for name, path in actors.items()}
    args.output.write_text(json.dumps({'workers': workers, 'checked': cases}, indent=2) + '\n')
    print(len(cases), 'admitted span edge cases decoded with matching streams.')


if __name__ == '__main__':
    main()
