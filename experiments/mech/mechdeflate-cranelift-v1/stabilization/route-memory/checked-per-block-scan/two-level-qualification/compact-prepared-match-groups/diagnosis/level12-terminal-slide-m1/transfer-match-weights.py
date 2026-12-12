from collections import defaultdict
from difflib import SequenceMatcher
from hashlib import sha256
from pathlib import Path
from shutil import copytree
import json
import re
import sys

job, library = map(Path, sys.argv[1:])
phase = 'mech_compact_numeric_488_vector'
pin = '647d28c3b17dfcd54ad10aa1dcdb405c1d2bbc9f71d8b83c08459a481a072927'
old_layout = '92b75dd814b970c8300258bf3d507c64485cb8bc2df337ad16ae0f8b86a52afb'
prior = json.loads((library/'profiles'/f'{pin}.json').read_text())
def capture(dir, symbol):
    s = (job/dir/f'{symbol}.vcode').read_text()
    return s.split(';; REGALLOC_INPUT_BEGIN\n',1)[1].split(';; REGALLOC_INPUT_END\n',1)[0]

candidate = capture('match-weights-only', phase)
cost_pin = 'dabf2733c1fa9a06dcc55176e438d1779aa800bacd300f0583138ce88b7da958'
cost = json.loads((library/'profiles'/f'{cost_pin}.json').read_text())
assert capture('cost-capture','mech_compact_numeric_3022_no_growth_composed') == cost['expected_vcode']

def blocks(code):
    parts = re.split(r'(?m)^Block (\d+)\(',code)
    return {
        int(i): (tuple(map(int, re.findall(r'successor: Block (\d+)\(', body))), tuple(
            re.sub(r'\b(?:label|%v|v|block)\d+\b','v',s)
            for s in re.findall(r'(?m)^\s*Inst \d+: (.*)$',body)
        ))
        for i, body in zip(parts[1::2],parts[2::2])
    }

def jump(block):
    edges, ops = block
    return len(edges)==1 and len(ops)==1 and ops[0].startswith('b ')

def significant(blocks):
    return [(i,len(edges),ops) for i,(edges,ops) in blocks.items() if not jump((edges,ops))]
old, new = map(blocks,(prior['expected_vcode'],candidate))
a,b = significant(old),significant(new)
matcher = SequenceMatcher(None,[row[1:] for row in a],[row[1:] for row in b],autojunk=False)
anchors = {
    b[j+k][0]:a[i+k][0]
    for i,j,n in matcher.get_matching_blocks()
    for k in range(n)
}
weights = {new:prior['block_frequencies'][old] for new,old in anchors.items()}

def through_jumps(blocks, start):
    route=[]
    at=start
    while jump(blocks[at]) and at not in route:
        route.append(at)
        at=blocks[at][0][0]
    return at,route

# Use matching edges to transfer weights on the straight-line routes
# between matched groups. Unmatched operations retain the default.
corridors={}
for current, original in anchors.items():
    for this, before in zip(new[current][0],old[original][0],strict=True):
        dst, pathway = through_jumps(new,this)
        prev, old_pathway = through_jumps(old,before)
        if anchors.get(dst) != prev or not old_pathway:
            continue
        for node in pathway:
            corridors.setdefault(node,set()).update(prior['block_frequencies'][i] for i in old_pathway)
weights.update((i,next(iter(w))) for i,w in corridors.items() if len(w)==1)
assert len(weights)>len(new)//2
out=job/'weighted'
out.mkdir()
copytree(library/'profiles',out/'profiles')
payload=(json.dumps({'expected_vcode':candidate,'block_frequencies':[weights.get(i,1) for i in range(len(new))]},
                   separators=(',',':'))+'\n').encode()
digest=sha256(payload).hexdigest()
(out/'profiles'/f'{digest}.json').write_bytes(payload)
text=(library/'compiler.mcfg').read_text().replace(pin,digest)
pattern=r'(?m)^      \{\n        symbol: :'+phase+r'\n        path: "profiles/'+old_layout+r'\.json"\n        sha256: "'+old_layout+r'"\n      \}\n'
text,n=re.subn(pattern,'',text)
assert n==1
(out/'compiler.mcfg').write_text(text)
(out/'correspondence.json').write_text(json.dumps({
    'matches':anchors, 'old_blocks':len(old),'new_blocks':len(new),'carried_weights':len(weights),
    'old_profile':pin,'new_profile':digest,'same_cost_profile':cost_pin,
},indent=2)+'\n')
print(len(weights),'of',len(new),'weights',len(anchors),'instruction sequence matches')
