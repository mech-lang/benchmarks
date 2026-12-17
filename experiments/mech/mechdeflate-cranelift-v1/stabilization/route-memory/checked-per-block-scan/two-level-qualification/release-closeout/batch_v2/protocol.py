"""Unaveraged worker records. All arithmetic starts with integer hardware ticks."""
import itertools
import re
from pathlib import Path

from support import blob, checked, inventory, read, require, same
from .build import VERSION

ACTORS = ('mech-control','mech-experiment','roc','libdeflate')
TIMEBASE = (125, 3)  # Qualification host, numerator and denominator in ns.
MAX_TICK = 2**64-1


def layout(stage, direction, pair, smoke):
    same(set(pair),{'control','candidate'},'slots')
    same(set(pair.values()),{'F','archive'},'roles')
    require(direction in ('forward','reverse'),'direction')
    actors = ACTORS if direction == 'forward' else ACTORS[::-1]
    roles = dict(zip(ACTORS,(pair['control'],pair['candidate'],'roc','libdeflate')))
    fixtures = read(stage/'fixtures.json')
    inventory(fixtures,'name',81)
    oracle = inventory(read(stage/'pinned-peers/libdeflate-output-oracle.json'),'case',81)
    cases = list(enumerate(fixtures))
    if direction == 'reverse':
        cases.reverse()
    if smoke:
        cases = [(i,x) for i,x in cases if x['name']=='seven-stored-prefix']
    same(len(cases),1 if smoke else 81,'case inventory')
    return actors,roles,cases,oracle


def schedule(actors, index):
    orders = list(itertools.permutations(actors))*2
    offset = index % len(orders)
    return orders[offset:] + orders[:offset]


def case_spec(dest, case, peer, actors, roles, ids):
    src = checked(Path(case['input']),case['input_sha256'])
    prefix = Path(case['prefix']).read_bytes()
    expected = checked(Path(case['expected']),case['expected_sha256']).read_bytes()
    same((src.stat().st_size,len(prefix),len(expected)-len(prefix)),
         (case['input_bytes'],case['prefix_bytes'],case['raw_bytes']),'lengths')
    same(expected[:len(prefix)],prefix,'prefix')
    same(peer['capacity'],case['capacity'],'C capacity')
    digest = blob(expected[len(prefix):])
    same(peer['matches_reference_bytes'],digest==peer['output_sha256'],'stream identity')
    n = 512 if case['input_bytes'] < 8 else 64 if case['input_bytes'] <= 1024 else 1
    workers = {}
    for slot in actors:
        name = roles[slot]
        is_c = name=='libdeflate'
        body = peer['output_sha256'] if is_c else digest
        cmd = [str(dest/name),str(src),case['prefix'],case['expected'],str(case['capacity']),str(n),body]
        workers[slot] = dict(role=name, binary=ids[name], argv=cmd, body_sha256=body,
                             raw_bytes=peer['raw_bytes'] if is_c else case['raw_bytes'])
    return dict(protocol=VERSION,name=case['name'],input=case['input_sha256'],prefix=blob(prefix),
                expected=case['expected_sha256'], count=n, workers=workers)


def integer(s):
    require(len(s)<=20 and re.fullmatch('[1-9][0-9]*',s) and int(s)<=MAX_TICK,'nonpositive or invalid ticks/count')
    return int(s)


def decode(line, spec, actor, index, *, warm=True):
    fields = line.split(' ')
    worker = spec['workers'][actor]
    is_warm = index == 0 and warm
    same(fields[:3],[worker['role'],'W' if is_warm else 'B',str(index)],'actor/command/sequence')
    ticks, checked_calls, digest, wall, size, *spans = fields[3:]
    ticks, wall = integer(ticks),integer(wall)
    require(wall>=ticks,'impossible clock')
    same((integer(size),digest),(worker['raw_bytes'],worker['body_sha256']),'stream')
    if is_warm:
        require(wall*TIMEBASE[0]>=200_000_000*TIMEBASE[1],'short warmup')
        same(sum(map(integer,spans)),ticks,'warmup ticks')
    else:
        same(spans,[],'single measured interval')
    same(integer(checked_calls),spec['count']*(len(spans) if is_warm else 1),'verified calls')
    return ticks
