"""Verify vector arithmetic in the two archive builds with macOS otool."""
from pathlib import Path
import json, hashlib, subprocess, sys, re, collections

before, after, log, target = map(Path, sys.argv[1:])
def h(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def code(p):
    sections = {}
    lines = subprocess.check_output(['otool', '-tvV', p]).decode().splitlines()
    current = None
    for line in lines:
        if line.startswith('_') and line.endswith(':'):
            current = line[1:-1]
            sections[current] = []
        elif current and re.match(r'^[0-9a-f]+\s+', line):
            sections[current].append(line.split(None, 1)[1])
    return sections

def details(lines):
    tally = collections.Counter(x.split()[0] for x in lines)
    return dict(instructions=len(lines), scalar_mul=tally['mul'], vector_mul=tally['mul.4s'],
                window_swizzle=tally['tbl.16b'], shifts=[x for x in lines if x.startswith('ushr.4s')],
                selected_vector_arithmetic=[x for x in lines if x.startswith(('tbl.', 'mul.4s', 'ushr.4s'))])

def entry(pkg, level):
    return pkg / ('levels/6' if level==6 else 'build') / 'program.o'

expected = {name:int(n) for name,n in re.findall(r'(\w+) grouped sliding products: (\d+)', log.read_text())}
assert len(expected)==6 and sum(expected.values())==9
base, current = (entry(pkg, 6) for pkg in [before, after])
old, new = code(base), code(current)
assert h(entry(before,12)) == h(entry(after,12))
record = dict(prior_level6_sha256=h(base), level6_sha256=h(current), unchanged_level12_sha256=h(entry(after,12)),
              description='Static machine instructions inside each affected function. These counts do not measure how often a function executes.',
              functions={})
for name, n in expected.items():
    a,b = details(old[name]), details(new[name])
    print(name, n, a['scalar_mul'], b['scalar_mul'], b['vector_mul'], b['window_swizzle'], b['shifts'])
    record['functions'][name] = dict(groups=n, before=a, after=b)
    assert b['vector_mul']-a['vector_mul']==n and len(b['shifts'])-len(a['shifts'])==n
target.write_text(json.dumps(record, indent=2)+'\n')
