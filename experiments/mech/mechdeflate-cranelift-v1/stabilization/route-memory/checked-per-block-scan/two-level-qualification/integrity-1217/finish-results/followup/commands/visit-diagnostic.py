from pathlib import Path
import sys,json
from statistics import median
base=Path("followup")
for p in [base/"control",base/"first",base/"second",base/"demand/first",base/"demand/second"]:
    cases=json.loads((p/"plan.json").read_text())["cases"]
    results={}
    for j,k in enumerate("ABBA"):
        for ln in (p/f"raw/visit-{j}-{k}.out").read_text().splitlines():
            row=ln.split()
            if row[0]=="case":
                idx=int(row[1])
            if row[0]=="batch":
                r=results.setdefault(idx,[[[]for a in range(4)] for j in range(4)])
                r[j][int(row[3])].append(int(row[6])/int(row[4]))
    for target in ['heldout-mixed-131073','131073','1048576','1048575','262144']:
        sel=[i for i,m in enumerate(cases) if m['case']==target or (m['study']=='size' and str(m['input_bytes'])==target)]
        for role in ((0,1) if len(sel)==1 else (0,)):
            vals=[sum(median(results[i][j][role]) for i in sel)/1e3 for j in range(4)]
            print(p,target,role,'ABBA µs',*[round(n,1) for n in vals],'B:A',round((vals[1]+vals[2])/(vals[0]+vals[-1]),3))
