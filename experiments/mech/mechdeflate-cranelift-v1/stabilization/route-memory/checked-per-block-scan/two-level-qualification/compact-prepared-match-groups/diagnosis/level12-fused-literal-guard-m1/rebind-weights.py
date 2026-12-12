from hashlib import sha256
from pathlib import Path
from shutil import copytree
import json
import re
import sys

candidate, lib = map(Path, sys.argv[1:])
phase = "mech_compact_numeric_3022_no_growth_composed"
pin = "dabf2733c1fa9a06dcc55176e438d1779aa800bacd300f0583138ce88b7da958"
profile = json.loads((lib/'profiles'/f'{pin}.json').read_bytes())
emitted = (candidate/'unweighted'/f'{phase}.vcode').read_text()
selected = emitted.split(';; REGALLOC_INPUT_BEGIN\n',1)[1].split(';; REGALLOC_INPUT_END\n',1)[0]

def block_shape(text):
    parts = re.split(r'(?m)^Block (\d+)\(', text)
    return {
        int(index): (
            int(match[1]) if (match := re.search(r'original IR block: block(\d+)', body)) else None,
            tuple(map(int, re.findall(r'successor: Block (\d+)\(', body))),
        )
        for index, body in zip(parts[1::2], parts[2::2])
    }

old, new = block_shape(profile['expected_vcode']), block_shape(selected)
assert len(old) == 294 and len(new) == 289
renamed = {2: (1084,1082), 3: (1085,1083), 4: (1083,1081), 64: (1081,1080), 282: (1080,1079)}
for index in range(284):
    assert old[index][1] == new[index][1], (index, old[index], new[index])
    assert (old[index][0],new[index][0]) == renamed.get(index, (old[index][0],)*2), index
assert new[284] == (None,(287,)) and old[284] == (None,(292,))
assert new[285] == (1077,(288,286)) and old[285] == (1077,(287,286))
assert new[286] == (None,(287,)) and old[286] == (None,(292,))
assert new[287] == old[292] == (1076,(5,))
assert new[288] == (1078,(283,)) and old[293] == (1079,(283,))
# The fused literal gate still performs the original header read and sends
# a rejected header to the original scalar visit. Weight the surviving
# append body by the original append, and the restart by the original exit.
matches = dict((index,index) for index in range(287))
matches.update({287:292, 288:293})
out = candidate/'weighted'
out.mkdir()
copytree(candidate/'profiles', out/'profiles')
payload = (json.dumps({
    'expected_vcode':selected,
    'block_frequencies':[profile['block_frequencies'][matches[index]] for index in range(len(new))],
}, separators=(',',':'))+'\n').encode()
digest=sha256(payload).hexdigest()
(out/'profiles'/f'{digest}.json').write_bytes(payload)
(out/'block-map.json').write_text(json.dumps({'matches':matches,'old_profile':pin,'new_profile':digest},indent=2)+'\n')
cfg=(candidate/'unweighted/compiler.mcfg').read_text()
cfg=cfg.replace('/unweighted/', '/weighted/')
entry=f'''      {{
        symbol: :{phase}
        path: "profiles/{digest}.json"
        sha256: "{digest}"
      }}
'''
anchor='    phase_register_weights: [\n'
assert cfg.count(anchor)==1
(out/'compiler.mcfg').write_text(cfg.replace(anchor,anchor+entry))
