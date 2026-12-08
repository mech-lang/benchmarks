"""Check exact streams for hash collisions, cached-row wrap, and short tails."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import json
import runpy


HASH_MULTIPLIER=506832829
WORD_MASK=(1<<32)-1


def key_from_hash(mixed):
    inverse=pow(HASH_MULTIPLIER,-1,1<<32)
    return ((mixed*inverse)&WORD_MASK).to_bytes(4,'little')


def fixtures():
    zero_bucket=key_from_hash(0x5ba7)
    different_bucket=key_from_hash(0x9de25ba7)
    same_bucket=key_from_hash(0x97e3)
    for length in (2049,4096,8192,9999):
        for label,first,collision,tail in (
            ('warm-wrap',zero_bucket,None,5),
            ('late-collision',zero_bucket,71,6),
            ('seeded-collision',different_bucket,None,7),
        ):
            rng=Random(length+tail)
            body=bytearray(first+b'abcabc')
            for record in range(2000):
                key=same_bucket if record==collision else zero_bucket
                noise=bytes(rng.choices(b'abcdefghklmnopqrs ',k=13+record%4))
                body.extend(key+bytes([65+record%5,97+record%7])+noise)
                if len(body)>=length:
                    break
            body=body[:length-tail]+zero_bucket+b'abc'[:tail-4]
            yield f'{label}-{length}',bytes(body)


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('harness',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('workers',nargs='+',type=Path)
    args=cli.parse_args()
    baseline=Path('quality-round/hot-addresses-and-flags/worker').resolve()
    actors={'baseline':baseline,**{worker.parent.name:worker.resolve() for worker in args.workers}}
    assert len(actors)==len(args.workers)+1
    verify=runpy.run_path(str(args.harness))['verify']
    checks={}
    with TemporaryDirectory() as directory:
        root=Path(directory)
        source,prefix=root/'source',root/'prefix'
        for index,(name,data) in enumerate(fixtures()):
            earlier=b'saved-prefix' if index%2 else b''
            source.write_bytes(data)
            prefix.write_bytes(earlier)
            digest=sha256(data).hexdigest()
            case={'name':name,'input':str(source),'prefix':str(prefix),'input_bytes':len(data),
                  'input_sha256':digest,'prefix_bytes':len(earlier),'capacity':len(earlier)+(len(data) if index%3 else 0)}
            observed=verify(case,actors)
            assert all(row==observed['baseline'] for row in observed.values()),(name,observed)
            checks[name]={'input_sha256':digest,'stream':observed['baseline']}
    pins={label:sha256(worker.read_bytes()).hexdigest() for label,worker in actors.items()}
    args.output.write_text(json.dumps({'actors':pins,'checks':checks},indent=2)+'\n')
    print(len(checks),'generated collision and tail cases independently decoded and matched the baseline.')


if __name__=='__main__':
    main()
