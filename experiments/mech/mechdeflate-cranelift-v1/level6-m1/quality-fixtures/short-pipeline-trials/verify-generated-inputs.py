"""Independently check short parsing near its length and lookahead boundaries."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy


LENGTHS = (257, 258, 263, 264, 265, 269, 271, 319, 320, 511, 512, 513, 1021, 1024, 2047, 2048)


def sample(length, high_bytes):
    random = Random(1500 + length + high_bytes)
    parts = [bytes(random.randrange(32, 124) for _ in range(n)) for n in (3, 4, 7, 8, 9, 15, 32, 59)]
    output = bytearray()
    while len(output) < length:
        output.extend(parts[random.randrange(len(parts))])
        output.append(random.randrange(128, 256) if high_bytes else random.randrange(32, 127))
    return bytes(output[:length])


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('harness', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--actor', action='append', required=True)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    verify = runpy.run_path(str(args.harness))['verify']
    actors = {label: Path(path).resolve() for label, path in (item.split('=', 1) for item in args.actor)}
    assert 'baseline' in actors
    result = {}
    for length in LENGTHS:
        for high in (False, True):
            name = f'{length}-{"mixed" if high else "ascii"}'
            data = sample(length, high)
            seed = b'compare-past-prefix' if high else b'short'
            source, prefix = args.output / f'{name}.bin', args.output / f'{name}.prefix'
            source.write_bytes(data)
            prefix.write_bytes(seed)
            case = {'name': name, 'input': str(source), 'prefix': str(prefix),
                    'input_bytes': length, 'input_sha256': sha256(data).hexdigest(),
                    'prefix_bytes': len(seed), 'capacity': len(seed) + (length if high else 0)}
            result[name] = {'input_sha256': case['input_sha256'], 'streams': verify(case, actors)}
    report = {
        'pins': {label: sha256(worker.read_bytes()).hexdigest() for label, worker in actors.items()},
        'checks': result,
        'changes_from_baseline': {
            actor: [case for case, row in result.items() if row['streams'][actor] != row['streams']['baseline']]
            for actor in actors if actor != 'baseline'
        },
    }
    (args.output / 'verified.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'{len(result)} generated short inputs independently decoded for {len(actors)} workers')
    print(report['changes_from_baseline'])


if __name__ == '__main__':
    main()
