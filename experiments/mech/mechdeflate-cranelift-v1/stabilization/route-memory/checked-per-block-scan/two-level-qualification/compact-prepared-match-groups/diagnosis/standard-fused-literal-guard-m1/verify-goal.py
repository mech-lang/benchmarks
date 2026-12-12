from pathlib import Path
from hashlib import sha256
import json
import sys

work, prior = map(Path,sys.argv[1:])
output = work/'standard-package'
library = output/'relocated/mechdeflate'
manifest = json.loads((library/'manifest.json').read_bytes())
assert sha256((library/'lib/libmechdeflate.a').read_bytes()).hexdigest() == manifest['archive_sha256']
summary={}
accepted=True
for level in (6,12):
    direct=json.loads((output/f'direct-level{level}.json').read_bytes())
    assert direct['level']==level
    previous_direct=json.loads((prior/f'standard-package/direct-level{level}.json').read_bytes())
    batches=work/f'batched-level{level}'
    result={}
    for direction in ('forward','reverse'):
        if level==6:
            obs=json.loads((batches/f'{direction}.json').read_bytes())
            ratios={case:row['paired_time_over_libdeflate']['candidate'] for case,row in obs.items()}
        else:
            rows=[json.loads(line) for line in (batches/f'{direction}.jsonl').read_text().splitlines()]
            assert len(rows)==81
            ratios={row['case']:row['ratio']['candidate'] for row in rows}
        assert len(ratios)==81
        losses={case:ratio for case,ratio in ratios.items() if ratio>=1}
        result[direction]={'wins':len(ratios)-len(losses),'losses':losses}
        accepted &= not losses
    for suite, n in [('fixtures',81),('silesia',12)]:
        data=direct['suites'][suite]
        rows=data['rows']
        frozen=previous_direct['suites'][suite]['rows']
        assert len(rows)==n and rows.keys()==frozen.keys()
        for case,row in rows.items():
            assert row['inflated'] is True, (level,suite,case)
            assert row['mech']['bytes']<=row['libdeflate']['bytes'], (level,suite,case)
            for actor in ('mech','libdeflate'):
                for field in ('bytes','sha256'):
                    assert row[actor][field]==frozen[case][actor][field], (level,suite,case,actor,field)
        result[f'{suite}_output_checks']={
            'frozen_streams_matching':n,
            'independently_inflated':n,
            'byte_identical_to_libdeflate':data['summary']['identical'],
        }
        if suite=='silesia':
            losses={case:{k:row[k]['ns'] for k in ('mech','libdeflate')} for case,row in rows.items() if row['time_ratio']>=1}
            result[suite]={'wins':n-len(losses),'losses':losses,'total_ratio':data['summary']['ratio'],
                           'x_ray':{actor:rows['x-ray'][actor]['ns'] for actor in ('mech','libdeflate')}}
            accepted &= not losses
    summary[str(level)]=result
current_level6=library/'levels/6/program.o'
prior_level6=prior/'standard-package/relocated/mechdeflate/levels/6/program.o'
level6_same = current_level6.read_bytes() == prior_level6.read_bytes()
with (output/'object-comparisons.txt').open('a') as out:
    line = 'Level 6 object is byte-identical to the preceding release.' if level6_same else 'Level 6 was rebuilt from the same assembled source and measured with its own emitted object.'
    out.write(line+'\n')
record={'archive_sha256':manifest['archive_sha256'],'meets_goal':accepted,'level6_object_matches_predecessor':level6_same,'results':summary}
(work/'goal-qualification.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
sys.exit(0 if accepted else 1)
