import csv
import json
from pathlib import Path
import sys

run, output = map(Path,sys.argv[1:3])
title = sys.argv[3]
diagnostic = Path(sys.argv[4]) if len(sys.argv)>4 else None
result = run/'standard-package'
pin=(result/'archive.sha256').read_text().split()[0]
direct={}
warm={}
for level in (6,12):
    direct[level]=json.loads((result/f'direct-level{level}.json').read_text())['suites']
    warm[level]={}
    for direction in ('forward','reverse'):
        if level==6:
            cases=json.loads((run/f'batched-level{level}'/f'{direction}.json').read_text())
            warm[level][direction]={case:(d['median_ns_per_call']['candidate'],d['median_ns_per_call']['libdeflate'],
                      d['paired_time_over_libdeflate']['candidate']) for case,d in cases.items()}
        else:
            records=map(json.loads,(run/f'batched-level{level}'/f'{direction}.jsonl').open())
            warm[level][direction]={r['case']:(r['median_ns']['candidate'],r['median_ns']['libdeflate'],
                      r['ratio']['candidate']) for r in records}
        assert len(warm[level][direction])==81
    assert len(direct[level]['fixtures']['rows'])==81 and len(direct[level]['silesia']['rows'])==12

rows=[]
text=[f"# {title}","",f"M1 standard archive SHA-256 `{pin}`.","",
      "Ratios divide Mech time by libdeflate time. Below 1× is a Mech win.", "",
      "## Silesia", "", "One timed call per actor and file. All times are milliseconds.", "",
      "| File | L6 Mech | L6 libdeflate | L6 ratio | L12 Mech | L12 libdeflate | L12 ratio |",
      "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
def format_triplet(m,l,ratio,scale):
    return f"{m/scale:,.3f} | {l/scale:,.3f} | {ratio:.4f}×"

for case in direct[6]['silesia']['rows']:
    values=[]
    for level in (6,12):
        d=direct[level]['silesia']['rows'][case]
        vals=(d['mech']['ns'],d['libdeflate']['ns'],d['time_ratio'])
        rows.append((pin,'direct','silesia',level,case,d['first'],*vals))
        values.append(format_triplet(*vals,1e6))
    text.append(f"| {case} | "+' | '.join(values)+' |')
totals=[]
for level in (6,12):
    d=direct[level]['silesia']['summary']
    totals.append(format_triplet(d['totals']['mech']['ns'],d['totals']['libdeflate']['ns'],d['ratio'],1e6))
text.append('| **Total** | '+' | '.join(totals)+' |')
print('\n'.join(text[8:]))
for level in (6,12):
    text.extend(["", f"## Level {level} warmed fixtures", "",
                 "Times are median microseconds per call. Ratios combine the paired actor slots in each traversal.",
                 "", "| Fixture | Fwd Mech | Fwd libdeflate | Fwd ratio | Rev Mech | Rev libdeflate | Rev ratio |",
                 "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for case in warm[level]['forward']:
        values=[]
        for direction in ('forward','reverse'):
            vals=warm[level][direction][case]
            rows.append((pin,'warmed','fixtures',level,case,direction,*vals))
            values.append(format_triplet(*vals,1e3))
        text.append(f"| {case} | "+' | '.join(values)+' |')
text.extend(["","## One-call fixtures","","All times are microseconds.",
             "","| Fixture | L6 Mech | L6 libdeflate | L6 ratio | L12 Mech | L12 libdeflate | L12 ratio |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
for case in direct[6]['fixtures']['rows']:
    values=[]
    for level in (6,12):
        d=direct[level]['fixtures']['rows'][case]
        vals=(d['mech']['ns'],d['libdeflate']['ns'],d['time_ratio'])
        rows.append((pin,'direct','fixtures',level,case,d['first'],*vals))
        values.append(format_triplet(*vals,1e3))
    text.append(f"| {case} | "+' | '.join(values)+' |')
if diagnostic:
    pins=json.loads((diagnostic/'pins.json').read_text())
    diag=pins['candidate_archive']
    data={}
    for direction in ('forward','reverse'):
        data[direction]={r['case']:r for r in map(json.loads,(diagnostic/f'{direction}.jsonl').open())}
    text.extend(["","## New Level 12 candidate screen","",
                 f"Diagnostic link SHA-256 `{diag}`. Times are median microseconds per call.",
                 "", "| Fixture | Fwd Mech | Fwd libdeflate | Fwd ratio | Rev Mech | Rev libdeflate | Rev ratio |",
                 "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for case in data['forward']:
        values=[]
        for direction in ('forward','reverse'):
            r=data[direction][case]
            vals=(r['median_ns']['candidate'],r['median_ns']['libdeflate'],r['ratio']['candidate'])
            rows.append((diag,'diagnostic_warmed','fixtures',12,case,direction,*vals))
            values.append(format_triplet(*vals,1e3))
        text.append(f"| {case} | "+' | '.join(values)+' |')
output.with_suffix('.md').write_text('\n'.join(text)+'\n')
with output.with_suffix('.csv').open('w',newline='') as file:
    writer=csv.writer(file,lineterminator='\n')
    writer.writerow(['archive_sha256','method','suite','level','case','direction_or_first_actor',
                     'mech_ns','libdeflate_ns','mech_over_libdeflate'])
    writer.writerows(rows)
print('Wrote',len(rows),'timing comparisons')
