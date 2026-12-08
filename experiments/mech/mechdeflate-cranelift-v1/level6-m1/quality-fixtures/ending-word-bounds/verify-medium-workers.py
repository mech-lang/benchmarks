"""Independently decode the fixture stream and exercise medium-parser bounds."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
from tempfile import TemporaryDirectory


BASELINE = 'short-admitted-codebook-groups'
LENGTHS = (2048, 2049, 2054, 2056, 4095, 4097, 4999, 5000, 5001, 8191, 8193, 9998, 9999, 10000, 10001)


def generate(length, seed):
    rng = Random(23552+seed)
    alphabet = (5,7,9,15,44,45,80,128,256)[seed%9]
    values = rng.sample(range(128+(seed%2)*128), min(alphabet,128+(seed%2)*128))
    patterns = [bytes(rng.choices(values,k=k)) for k in (3,4,5,7,8,13,16,65,258)]
    result = bytearray()
    while len(result)<length:
        for _ in range(rng.randrange(4)):
            result.extend(patterns[rng.randrange(6)])
        if seed%3:
            result.append(rng.choice(values))
        result.extend(rng.choice(patterns))
    return bytes(result[:length])


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('inventory',type=Path)
    parser.add_argument('harness',type=Path)
    parser.add_argument('--generated',action='store_true')
    parser.add_argument('candidate',nargs='+')
    args = parser.parse_args()
    actors = {name: (Path('quality-round')/name/'worker').resolve() for name in (BASELINE,*args.candidate)}
    verify = runpy.run_path(str(args.harness))['verify']
    rows = {case['name']:verify(case,actors) for case in json.loads(args.inventory.read_bytes())}
    pins = {name: sha256(exe.read_bytes()).hexdigest() for name,exe in actors.items()}
    for name in args.candidate:
        changed = [case for case, result in rows.items() if result[name]!=result[BASELINE]]
        record = {'worker_sha256':pins[name],'correctness_failures':[],
                  'rows':{case:results[name] for case,results in rows.items()},'changes_from_baseline':changed}
        (Path('quality-round')/name/'verified.json').write_text(json.dumps(record,indent=2)+'\n')
        print(name,len(rows),'decoded, stream changes',changed,flush=True)
        assert not changed, (name,changed)
    if not args.generated:
        return

    generated = {}
    with TemporaryDirectory() as directory:
        root = Path(directory)
        source,prefix = root/'data',root/'prefix'
        for length in LENGTHS:
            for seed in range(9):
                name = f'{length}-{seed}'
                raw = generate(length,seed)
                seed_prefix = b'destination-prefix' if seed%2 else b''
                source.write_bytes(raw)
                prefix.write_bytes(seed_prefix)
                case = {'name':name,'input':str(source),'prefix':str(prefix),
                        'capacity':len(seed_prefix)+(length if seed%3 else 0),
                        'input_bytes':length,'input_sha256':sha256(raw).hexdigest(),'prefix_bytes':len(seed_prefix)}
                result = verify(case,actors)
                assert all(stream==result[BASELINE] for stream in result.values()), (name,result)
                generated[name] = {'source_sha256':case['input_sha256'],'streams':result}
    report = {'pins':pins,'checks':generated}
    output = Path('quality-round/medium-generated-verification.json')
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(len(generated),'generated cases decoded with identical streams for',len(actors),'builds',flush=True)


if __name__=='__main__':
    main()
