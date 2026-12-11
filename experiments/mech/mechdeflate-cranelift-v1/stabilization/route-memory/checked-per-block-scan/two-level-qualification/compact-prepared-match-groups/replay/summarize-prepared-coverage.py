from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import sys

ref, out=map(Path,sys.argv[1:3])
corpus=json.loads((ref/'silesia/corpus.json').read_text())['files']
log=(out/'coverage.log').read_text()
lines=[line for line in log.splitlines() if line.startswith('prepared-coverage ')]
assert len(lines)==len(corpus), (len(lines),len(corpus),log[-1000:])
header=re.compile(r'^prepared-coverage (\d+) \((\d+), (\d+), (\d+)\) \[')
row=re.compile(r'\((\d+), (\d+), (\d+), (-?\d+)\)')
summary={}
for (name, identity), line in zip(corpus.items(), lines, strict=True):
    m=header.match(line)
    size, calls, length, tokens=map(int,m.groups())
    assert size==(ref/'silesia'/name).stat().st_size
    groups=defaultdict(list)
    mismatches=Counter()
    floors=Counter()
    found=Counter()
    total=0
    for position, thru, live, ready in (map(int,match.groups()) for match in row.finditer(line,m.end())):
        total+=1
        if ready == -2:
            found['geometry']+=1
            continue
        page=position//16384
        groups[page].append((live,ready))
        floors[live]+=1
        found['matching' if live==ready else 'unavailable' if ready==-1 else 'unprepared' if ready==0 else 'floor_mismatch']+=1
    for values in groups.values():
        mismatches.update({(live,ready) for live, ready in values if ready>0 and live!=ready})
    data=dict(
        input_bytes=size, attempts=total, pin_outcome=dict(found),
        live_floors=dict(floors),
        page_requests=len(groups), page_ready=sum(any(ready>0 for _,ready in v) for v in groups.values()),
        page_applied_floor=sum(any(ready==live for live,ready in v) for v in groups.values()),
        mismatched_page_floors=[dict(live=key[0],prepared=key[1],pages=count) for key,count in mismatches.most_common()],
        apply_calls=calls, applied_bytes=length, applied_tokens=tokens,
        applied_fraction=length/size,
    )
    eligible={i:v[0][0] for i,v in groups.items()}
    hist={}
    for lag in (1,4,8,16,32,48):
        hits=total_hist=0
        for page,floor in eligible.items():
            previous=eligible.get(page-lag)
            if previous is not None:
                total_hist+=1
                hits+=floor==previous
        hist[lag]=dict(equal=hits,observed=total_hist)
    data['floor_stability_pages_behind']=hist
    summary[name]=data
    print(f"{name:<8} {length/size:5.1%} group coverage  {data['page_applied_floor']:4}/{data['page_ready']:<4} matching/ready pages  {len(groups)} requested  "
          f"{mismatches.most_common(4)}")
(out/'coverage-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
