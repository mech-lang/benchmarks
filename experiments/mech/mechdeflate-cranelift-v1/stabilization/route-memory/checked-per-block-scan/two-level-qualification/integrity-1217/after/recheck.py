"""Recompute the development draw identities. The decoder ran at collection time."""
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
from hashlib import sha256
import csv, json, sys

def check(condition, label):
    if not condition:
        raise ValueError(label)

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def get(p):
    return json.loads(p.read_bytes())

def verify(root, mode, levels):
    folder = root / ('safety-' + mode)
    report = (root/'variants'/('safety-' + mode + '.log')).read_text().splitlines()
    names = ['production-consumer','bounded','stack-boundary','boundaries']
    check(report == [s + ' ok' for s in names] + ['415 cases 0 mismatches']*len(levels),mode)
    for name in names:
        info = get(folder/(name+'.json'))
        check(info['diagnostic']==mode and info['inputs'] and len(info['binary'])==64,name)
    for level in levels:
        files = folder / ('draw-' + str(level))
        draw = get(files/'draw.json')
        spec = get(files/'spec.json')
        check(draw['protocol'] == digest(files/'spec.json') and spec['level']==level, 'protocol')
        workers = {Path(k).name:v for k,v in spec['workers'].items()}
        check(workers == {'stream-qualification.py':digest(source),
                          'original':get(folder/'original.json')['binary'],
                          'changed':get(folder/'changed.json')['binary']}, 'identities')
        status = get(files/'baseline.json')
        check(status == get(files/'candidate.json') and status['exit']==0, 'replies')
        for who in ('baseline','candidate'):
            check(not (files/(who+'.stderr')).read_bytes(), 'diagnostics')
        with (files/'rows.csv').open() as f:
            rows = list(csv.DictReader(f))
        check(len(rows)==415, 'row count')
        for i, ((kind, data), row) in enumerate(zip(gen.sample(draw['seed']), rows, strict=True)):
            check((str(i),kind,str(len(data)),sha256(data).hexdigest()) ==
                  tuple(row[k] for k in ('case','kind','length','input')), 'case')
            check(row['before']==row['after'] and len(bytes.fromhex(row['before']))==32, 'output')
            check(all(row[k]=='True' for k in ('valid_before','valid_after','equal')), 'stream validation')
        print(mode,level,len(rows),'paired records, input hashes regenerated')

def limits(root):
    p = root/'fixed-limits-2'
    expected = int((p/'ceiling.txt').read_text())
    check(expected==1560493937669909,'recorded baseline cap')
    fixed = None
    seen = set()
    for arm in ('baseline','rounded','exact','tree'):
        keys = [line.split()[0] for line in (p/(arm+'.sha')).read_text().splitlines()]
        check(len(keys)==7 and all(len(bytes.fromhex(x))==32 for x in keys), 'hashes')
        check(keys[-1] == digest(here/'limit.c'), 'driver')
        check(fixed is None or fixed == keys[2:], 'different dependency')
        fixed = keys[2:]
        seen.add(keys[1])
        success = arm in ('baseline','exact')
        verdict = 'stream verified' if success else 'work limit reached, previous result preserved'
        check((p/(arm+'.log')).read_text()==verdict+'\n', arm)
        if arm in ('tree','exact'):
            folder = root / ('safety-' + ('direct' if success else 'tree'))
            check(keys[1] in get(folder/'changed.json')['inputs'].values(), 'module identity')
            matches = [int(s.split()[-1]) for s in (folder/'production-consumer.log').read_text().splitlines()
                       if s.startswith('level 12, 200003 input bytes, work boundary ')]
            check(len(matches)==1 and (matches[0]<=expected)==success, 'work contract')
        print(arm,expected,verdict)
    check(len(seen)==4,'four distinct modules')

if __name__ == '__main__':
    root = Path(sys.argv[1])
    here = Path(__file__).resolve().parent
    source = here / 'stream-qualification.py'
    spec = spec_from_file_location('gen', source)
    gen = module_from_spec(spec)
    spec.loader.exec_module(gen)
    limits(root)
    verify(root,'direct',[6,12])
    verify(root,'tree',[12])
    verify(root,'demand',[6])
