"""Compare checked work records in two pairs of objects. No production code is executed."""
import sys, json, random, struct
from hashlib import sha256
from pathlib import Path
previous, current, references, output = map(Path, sys.argv[1:])
M = (1 << 64) - 1
def read(path):
    return json.loads(path.read_bytes())
def text_section(b):
    assert struct.unpack_from('<I',b)[0]==0xfeedfacf
    off=32
    for _ in range(struct.unpack_from('<I',b,16)[0]):
        cmd,size=struct.unpack_from('<II',b,off)
        if cmd==0x19:
            for i in range(struct.unpack_from('<I',b,off+64)[0]):
                at=off+72+80*i
                if b[at:at+16].rstrip(b'\0')==b'__text' and b[at+16:at+32].rstrip(b'\0')==b'__TEXT':
                    base,n,offset=struct.unpack_from('<QQI',b,at+32)
                    return base,b[offset:offset+n]
        off+=size
    raise ValueError('Missing text section')

def contract(root, level):
    p = root / ('levels/6/program.o' if level == 6 else 'build/program.o')
    if not p.exists():
        p = root / f'level{level}/diagnostic.o'
    b = p.read_bytes()
    assert b.count(b'MCCTRT09') == 1
    offset = b.index(b'MCCTRT09')
    fixed, _, code_bytes, count, last, selected = struct.unpack_from('<6Q', b, offset+112)
    assert last == count-1 and 0 < count <= 2048
    records = [struct.unpack_from('<3Q', b, offset+160+i*24) for i in range(count)]
    assert sorted((a,d) for op,a,d in records if op==1) == [(0,5),(1,5)]
    text = text_section(b)[1]
    return dict(nodes=count, fixed=fixed, selected=selected, code_bytes=code_bytes,
                text_sha256=sha256(text).hexdigest(), object_sha256=sha256(b).hexdigest()), records

def work(records, lengths):
    v = []
    for op,a,b in records:
        if op == 0: value = a
        elif op == 1: value = lengths[a]
        elif op == 2: value = v[a]+v[b]
        elif op == 3: value = v[a]*v[b]
        elif op == 4: value = min(v[a],v[b])
        elif op == 5: value = max(v[a],v[b])
        elif op == 6: value = v[a]//b
        elif op == 7: value = max(0,v[a]-b)
        else: raise ValueError(op)
        if value > M: return None
        v.append(value)
    return v[-1]

cases = [(f['input_bytes'],f['prefix_bytes']) for f in read(references/'level12-fixture-stage/fixtures.json')]
cases.extend((f['bytes'],0) for f in read(references/'silesia/corpus.json')['files'].values())
assert len(cases) == 93
boundaries = [0,1,2,3,6,7,8,255,256,4095,4096,32767,32768,65535,65536,65537,
              1048575,1048576,1048577,2**32-1,2**32,M//7,M//2,M-1,M]
edges = [(x,y) for x in boundaries for y in boundaries]
rng = random.Random(20261211)
pairs = [(rng.getrandbits(rng.randrange(65)),rng.getrandbits(rng.randrange(65))) for _ in range(1536)]
results = {}
for level in (6,12):
    a, old = contract(previous,level)
    b, new = contract(current,level)
    assert a['text_sha256'] == b['text_sha256'], (level,a,b)
    assert a['selected']==b['selected'] and a['code_bytes']==b['code_bytes']
    assert a['fixed']-b['fixed']==64*(len(old)-len(new))>0
    charges = []
    stats = {}
    for label,inputs in [('published',cases),('boundaries',edges),('deterministic',pairs)]:
        overflow = 0
        for pair in inputs:
            first, second = work(old,pair), work(new,pair)
            assert first == second, (level,pair,first,second)
            overflow += first is None
            if label == 'published':
                assert first is not None and first + a['fixed'] <= M
                charges.append(dict(input=pair[0],prefix=pair[1],dynamic=first))
        stats[label] = dict(pairs=len(inputs), both_overflow=overflow, mismatches=0)
    results[level]=dict(before=a,after=b,comparisons=stats,public_dynamic_work=charges)
    print(level, a['nodes'], b['nodes'], a['fixed']-b['fixed'], stats)
output.write_text(json.dumps(results,indent=2)+'\n')
