"""Check exact bytes around the ending index's overlap and rebase boundaries."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
from tempfile import TemporaryDirectory


def fixtures():
    tools = runpy.run_path(str(Path(__file__).with_name('verify-predecessor-edges.py')))
    key = tools['key_from_hash']
    end_words = (key(0x16000031), key(0x1600f821), key(0xa2310014))
    lengths = (2055, 4096, 8192, 9999, 10000, 16384, 32767, 32768, 32769, 65535, 65536, 65537, 98305, 131073)
    for length in lengths:
        for seed in (19, 29):
            rng = Random(length + seed)
            body = bytearray(key(0x77000317) + b'extension')
            while len(body) < length:
                tag = rng.randrange(11)
                body.extend(b'same-prefix' + end_words[tag % 3] + bytes([97 + tag]))
                body.extend(bytes(rng.choices(b' abcdefghijkmnoprstuvwxyz', k=4 + tag)))
                if tag % 4 == 0:
                    body.extend(b'xyxyxyxyx')
            body = body[:length]
            placements = []
            positions = (137, 1024, 2048, 32764, 32768, 32772, 33090, 65536, 65540, 98304)
            offsets = (1, 4, 7, 8, 31, 62, 32766, 32767, 32768, 32769)
            for at, distance in zip(positions, offsets, strict=True):
                width = 12 + ((at + seed) % 36)
                if at < distance or at + width > length:
                    continue
                before = at - distance
                if distance >= width:
                    body[at:at + width] = body[before:before + width]
                else:
                    pattern = body[before:at]
                    body[at:at + width] = (pattern * ((width + distance - 1) // distance))[:width]
                placements.append((at, distance, width))
            tail = 5 + seed % 4
            body[-tail:] = end_words[seed % 3] + b'abcd'[:tail - 4]
            yield f'end-index-{length}-{seed}', bytes(body), placements


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('harness', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('workers', nargs='+', type=Path)
    cli.add_argument('--baseline', type=Path, default=Path('quality-round/hot-addresses-and-flags/worker'))
    cli.add_argument('--allow-different', action='store_true')
    args = cli.parse_args()
    verify = runpy.run_path(str(args.harness))['verify']
    baseline = args.baseline.resolve()
    actors = {'baseline': baseline, **{worker.parent.name: worker.resolve() for worker in args.workers}}
    assert len(actors) == len(args.workers) + 1
    results = {}
    with TemporaryDirectory() as directory:
        paths = Path(directory)
        source, prefix = paths / 'source', paths / 'prefix'
        for index, (name, content, placements) in enumerate(fixtures()):
            seed = b'previous bytes' if index % 2 else b''
            source.write_bytes(content)
            prefix.write_bytes(seed)
            case = {'name': name, 'input': str(source), 'prefix': str(prefix), 'input_bytes': len(content),
                    'input_sha256': sha256(content).hexdigest(), 'prefix_bytes': len(seed),
                    'capacity': len(seed) + (len(content) if index % 3 else 0)}
            streams = verify(case, actors)
            row = {'source_sha256': case['input_sha256'], 'placements': placements, 'prefix_bytes': len(seed)}
            if args.allow_different:
                row['streams'] = streams
            else:
                assert all(observed == streams['baseline'] for observed in streams.values()), (name, streams)
                row['stream'] = streams['baseline']
            results[name] = row
    pins = {name: sha256(worker.read_bytes()).hexdigest() for name, worker in actors.items()}
    args.output.write_text(json.dumps({'actors': pins, 'checks': results}, indent=2) + '\n')
    if args.allow_different:
        print(len(results), 'constructed ending-word cases independently decoded.')
    else:
        print(len(results), 'constructed ending-word cases decoded with identical streams.')


if __name__ == '__main__':
    main()
