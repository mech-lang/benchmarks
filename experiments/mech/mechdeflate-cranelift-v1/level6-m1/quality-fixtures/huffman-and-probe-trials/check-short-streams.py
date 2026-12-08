"""Compare independently decoded short streams from two Level 6 workers."""

from hashlib import sha256
from pathlib import Path
import json
import random
import runpy
import sys
from tempfile import TemporaryDirectory


def check(harness, incumbent, candidate, result):
    verify = runpy.run_path(str(harness))['verify']
    seed = 405881
    rng = random.Random(seed)
    fixtures = []
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        source, destination = (root / name for name in ('input', 'prefix'))
        for size in (257, 264, 511, 512, 513, 1019, 1024, 2048, 2049):
            for alphabet in (5, 17, 53, 113):
                distribution = sorted(rng.sample(range(256), alphabet))
                original = bytes(rng.choices(distribution, range(alphabet, 0, -1), k=size))
                extra = rng.randbytes((size + alphabet) % 17)
                source.write_bytes(original)
                destination.write_bytes(extra)
                fixture = {
                    'name': f'{size}-{alphabet}',
                    'input': str(source),
                    'prefix': str(destination),
                    'capacity': len(extra) + 64,
                    'input_bytes': size,
                    'input_sha256': sha256(original).hexdigest(),
                    'prefix_bytes': len(extra),
                }
                outputs = verify(fixture, {'incumbent': incumbent, 'candidate': candidate})
                assert outputs['incumbent'] == outputs['candidate'], (fixture['name'], outputs)
                fixtures.append({
                    'name': fixture['name'],
                    'input_sha256': fixture['input_sha256'],
                    'prefix_sha256': sha256(extra).hexdigest(),
                    'streams': outputs,
                })
    evidence = {'seed': seed, 'independent_stream_decodes': len(fixtures), 'fixtures': fixtures}
    result.write_text(json.dumps(evidence, indent=2) + '\n')
    print(f'{len(fixtures)} generated short streams decoded and reproduced the incumbent', flush=True)


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
