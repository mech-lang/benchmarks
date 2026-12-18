"""Descriptive checks across every scheduled visit. The formal gate remains separate."""
import csv
import sys
from pathlib import Path
from statistics import median
from collections import defaultdict

def read(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))

def save(p,rows):
    if not rows: raise ValueError("Empty diagnostics")
    with p.open("x",newline="") as f:
        writer=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def run(src,dest):
    dest.mkdir()
    raw=src/"runs"
    trace=read(raw/"diagnosis/first-access.csv")
    if len(trace)!=261 or len({r['id'] for r in trace})!=261:
        raise ValueError("diagnostic inventory")
    sources={(r["study"],r["case"],r["bytes"]):r for r in trace}
    files=[("control",raw/"control-report")]
    for label,base in (("stripe",raw),("demand",raw/"demand")):
        files += [(label+"_"+tag,base/(tag+"-report")) for tag in ("first","second")]
    key=lambda r:(r['index'],r['study'],r['case'],r['input_bytes'],r['input_sha256'],r['prefix_sha256'],r['policy'])
    data={}
    groups=[]
    for tag,path in files:
        rows=read(path/"cases.csv")
        data[tag]={key(r):r for r in rows}
        if len(rows)!=498 or len(data[tag])!=498 or data[tag].keys()!=data['control'].keys():
            raise ValueError("inconsistent inventory")
        grouped=defaultdict(list)
        for r in rows:
            event=sources[r['study'],r['case'],r['input_bytes']]
            subsets=['all',r['study']]
            if r['study']=='size':subsets.append("size-"+r['input_bytes'])
            if event['first']:subsets.append("deferred-start")
            if 2*32768+4<=int(r['input_bytes'])<32768+8*16384+4:
                subsets.append("shorter-than-stripe")
            for subset in subsets:grouped[subset,r['policy']].append(r)
        for (g,life),cells in sorted(grouped.items()):
            def times(k):return [float(c[k]) for c in cells]
            def lower(k):return sum(x<1 for x in times(k))
            def sums(a,b):return sum(times(a))/sum(times(b))
            groups.append(dict(study=tag,subset=g,policy=life,n=len(cells),
                median_B_A=median(times('B_over_A')),sum_B_A=sums('B_mech_ns','A_mech_ns'),
                median_C_C=median(times('C_over_C')),sum_C_C=sums('B_c_ns','A_c_ns'),
                A_wins=lower('A_ratio'),B_wins=lower('B_ratio'),A_upper_below=lower('A_upper'),B_upper_below=lower('B_upper'),
                B_improved_both_halves=sum(c['repeat_benefit']=='True' for c in cells),
                B_lost_both_halves=sum(min(float(r['early_change']),float(r['late_change']))>1 for r in cells),
                gained=sum(float(c['B_ratio'])<1<=float(c['A_ratio']) for c in cells),
                lost=sum(c['flipped_loss']=='True' for c in cells),
                B_split=sum(c["B_order_split"]=='True' for c in cells),B_uncertain=sum(c["B_unresolved"]=='True' for c in cells)))
    save(dest/"groups.csv",groups)
    changes=[]
    for variant in ('stripe','demand'):
        for k,control in data['control'].items():
            first,second=(data[variant+"_"+i][k] for i in ('first','second'))
            both=[first,second]
            halves=[float(r[x]) for r in both for x in ('early_change','late_change')]
            change={n:first[n] for n in ('study','case','input_bytes','policy','index')}
            change.update(proposal=variant,control_B_A=control['B_over_A'],control_C_C=control['C_over_C'])
            for name,row in zip(("first","second"),both):
                for m in ('B_over_A','C_over_C','A_ratio','B_ratio','A_mech_ns','B_mech_ns','B_c_ns','A_lower','A_upper','B_lower','B_upper','early_change','late_change','B_c_first','B_mech_first'):
                    change[name+'_'+m]=row[m]
            change.update(all_halves_faster=max(halves)<1,all_halves_slower=min(halves)>1,
                C_intervals_higher_twice=all(float(c['B_lower'])>float(c['A_upper']) for c in both),
                C_intervals_lower_twice=all(float(c['B_upper'])<float(c['A_lower']) for c in both),
                B_wins_both_orders_twice=all(max(float(c['B_mech_first']),float(c['B_c_first']))<1 for c in both),
                flipped_loss_twice=all(c['flipped_loss']=='True' for c in both),
                flipped_gain_twice=all(float(c['B_ratio'])<1<=float(c['A_ratio']) for c in both))
            changes.append(change)
    save(dest/"changes.csv",changes)
    save(dest/"exceptions.csv",[r for r in changes if
        max(float(r[a+'_'+m]) for a in ('first','second') for m in ('B_over_A','B_upper','B_mech_first','B_c_first','early_change','late_change'))>=1])
    for variant in ('stripe','demand'):
        sel=[r for r in changes if r['proposal']==variant]
        for flag in ("all_halves_faster","all_halves_slower","C_intervals_higher_twice","C_intervals_lower_twice","flipped_loss_twice","flipped_gain_twice"):
            flagged=[r for r in sel if r[flag]]
            print(variant,flag,len(flagged),[(r['case'],r['input_bytes'],r['policy']) for r in flagged][:10])
        for r in sel:
            if r['case']=='heldout-mixed-131073':
                print(variant,r['policy'], 'unchanged B/A',r['control_B_A'])
                for name in ('first','second'):
                    print(name,*(f"{n} {float(r[name+'_'+n]):.5f}" for n in ('B_over_A','C_over_C','B_ratio','B_upper','A_mech_ns','B_mech_ns')))
if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))

