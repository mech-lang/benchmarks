from hashlib import sha256
from io import BytesIO
from pathlib import Path
from statistics import median
import json
import subprocess
import sys
import zlib

trial, package, references = map(Path, sys.argv[1:])
fixtures = {
    case['name']: case
    for case in json.loads((references/'level12-fixture-stage/fixtures.json').read_bytes())
}
names = ('empty','one-stored','320-overlap','prefix-natural-1024',
         'reymont-prefix-1024','random-256')
phases = (
    'call-to-public-entry', 'validate-loans', 'prepare-invocation',
    'work-requirements', 'prepay-work', 'heap-setup', 'generated-entry',
    'take-result', 'drop-heap-and-publish', 'public-return',
)
rows = {}
for level in (6, 12):
    prior = json.loads((package/f'direct-level{level}.json').read_bytes())
    expected = prior['suites']['fixtures']['rows']
    rows[level] = {}
    for name in names:
        fixture = fixtures[name]
        source = Path(fixture['input']).read_bytes()
        prefix = Path(fixture['prefix']).read_bytes()
        samples = []
        for repeat in range(4):
            order = repeat % 2
            request = f"{fixture['input']} {fixture['prefix']} {fixture['capacity']} {order}\n"
            result = subprocess.run(
                [trial/'checkpoint-actor', str(level)], input=(request * 2).encode(),
                capture_output=True, check=True,
            )
            timings = iter(result.stderr.decode().splitlines())
            with BytesIO(result.stdout) as output:
                for ordinal in (1, 2):
                    mech, peer, m_size, p_size, _, _ = map(int,output.readline().split())
                    for actor, size in (('mech',m_size),('libdeflate',p_size)):
                        data = output.read(size)
                        assert len(data)==size and data.startswith(prefix)
                        stream = data[len(prefix):]
                        assert zlib.decompress(stream,-15)==source
                        assert sha256(stream).hexdigest()==expected[name][actor]['sha256']
                    stages = {}
                    for index, label in enumerate(phases, start=1):
                        observed, ns, minor, major = map(int, next(timings).split())
                        assert observed==index
                        stages[label]=dict(ns=ns,minor_faults=minor,major_faults=major)
                    samples.append(dict(first='mech' if order==0 else 'libdeflate',
                                        process=repeat,call=ordinal,mech_ns=mech,
                                        libdeflate_ns=peer,stages=stages))
                assert not output.read()
            assert next(timings, None) is None
        rows[level][name]=samples
        for ordinal in (1,2):
            group=[s['stages'] for s in samples if s['call']==ordinal]
            print(level,name,ordinal,
                  [(phase,round(median(s[phase]['ns'] for s in group)/1000,2),
                           median(s[phase]['minor_faults'] for s in group))
                   for phase in phases],flush=True)
(trial/'checkpoints.json').write_text(json.dumps(rows,indent=2)+'\n')
