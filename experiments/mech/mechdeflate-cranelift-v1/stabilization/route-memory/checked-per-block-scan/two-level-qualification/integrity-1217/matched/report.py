"""Report every paired row, including uncertain results. Never combine distinct protocols."""
from csv import DictWriter
from random import Random
from statistics import median
from itertools import groupby
import math

from protocol import ARMS, replay, load, same, need, sha, canonical

POLICIES = {"reuse":(0,2),"fresh":(1,3)}


def ratio(rows,m,c):
    return median(d[m][1] for d in rows)/median(d[c][1] for d in rows)


def bounded(values):
    # Retain exact second and fifteenth order statistics for 16 independent draw seeds.
    need(len(values)==16,"missing seeds")
    data=sorted(values)
    return data[1],data[14]


def intervals(pair,m,c,key):
    # Descriptive percentile intervals, re-sampling whole matched blocks within each visit/order.
    # No between-visit independence claim. The two compressor observations stay paired.
    rng=Random(sha(canonical(key).encode()))
    strata=[[d for d in visit if (d[m][0]<d[c][0])==order] for visit in pair for order in (True,False)]
    need(all(len(x)>0 for x in strata),"one-sided order")
    ratios=sorted(ratio([d for group in strata for d in rng.choices(group,k=len(group))],m,c)
                  for _ in range(1000))
    return ratios[24],ratios[975]


def measures(pair,policy,key):
    m,c=POLICIES[policy]
    blocks=pair[0]+pair[1]
    by_order=[[d for d in blocks if (d[m][0]<d[c][0])==order] for order in (True,False)]
    need(all(len(r)*2==len(blocks) for r in by_order),"unbalanced order")
    lo,hi=intervals(pair,m,c,key)
    value=ratio(blocks,m,c)
    mf,cf=[ratio(rows,m,c) for rows in by_order]
    v1,v2=[ratio(rows,m,c) for rows in pair]
    return dict(mech_ns=median(d[m][1] for d in blocks),c_ns=median(d[c][1] for d in blocks),
                ratio=value,mech_first=mf,c_first=cf,visit_one=v1,visit_two=v2,
                lower=lo,upper=hi,slower=value>1,tied=value==1,order_split=(mf<1)!=(cf<1),
                visit_split=(v1<1)!=(v2<1),unresolved=lo<=1<=hi)


def save(path,rows):
    need(rows,"empty report")
    with path.open("x",newline="") as f:
        w=DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def report(folder,pin,cases,output):
    visits,cold=replay(folder,pin,cases)
    output.mkdir()
    rows=[]
    for i,m in enumerate(cases):
        for policy,(role,c) in POLICIES.items():
            results={}
            for arm in ("A","B"):
                pair=[v[i] for v,a in zip(visits,ARMS,strict=True) if a==arm]
                results[arm]=measures(pair,policy,[i,policy,arm])
            a,b=results["A"],results["B"]
            meta={k:m[k] for k in ("panel","study","case","level","input_bytes","input_sha256",
                                   "prefix_bytes","prefix_sha256","capacity","result_capacity")}
            base=dict(index=i,**meta,policy=policy)
            for arm in ("A","B"):
                base.update({arm+"_"+k:v for k,v in results[arm].items()})
                if cold:
                    for actor,k in (("mech",role),("c",c)):
                        ns,rss=cold[arm,i,k]
                        base[arm+"_"+actor+"_cold_ns"]=ns
                        base[arm+"_"+actor+"_rss_bytes"]=rss
            change=b["mech_ns"]/a["mech_ns"]
            halves=[median(d[role][1] for d in visits[d1][i])/median(d[role][1] for d in visits[d0][i])
                    for d1,d0 in ((1,0),(2,3))]
            base.update(B_over_A=change,early_change=halves[0],late_change=halves[1],
                        C_over_C=b["c_ns"]/a["c_ns"],regression=change>1,
                        flipped_loss=a["ratio"]<1<=b["ratio"],repeat_benefit=max(halves)<1)
            rows.append(base)
    same(len(rows),2*len(cases),"lifetime coverage")
    save(output/"cases.csv",rows)
    def group(r):
        return r["panel"],r["level"],r["study"],r["policy"]
    summary=[]
    for key,items in groupby(sorted(rows,key=group),key=group):
        group_rows=list(items)
        for arm in ("A","B"):
            scores=[r[arm+"_ratio"] for r in group_rows]
            summary.append(dict(panel=key[0],level=key[1],study=key[2],lifetime=key[3],arm=arm,
                cases=len(scores),medians_below=sum(x<1 for x in scores),median_ratio=median(scores),
                both_orders=sum(max(r[arm+"_mech_first"],r[arm+"_c_first"])<1 for r in group_rows),
                split=sum(r[arm+"_order_split"] for r in group_rows),
                unresolved=sum(r[arm+"_unresolved"] for r in group_rows)))
    save(output/"summary.csv",summary)
    factors=[r for r in rows if r["study"]=="contrast"]
    if factors:
        def cell(r):
            seed,n,k,d=r["case"].split("-")
            return r["panel"],int(n),int(k),d,r["policy"]
        factors_out=[]
        for k,items in groupby(sorted(factors,key=cell),key=cell):
            block=list(items)
            same(sorted(int(r["case"].split("-")[0]) for r in block),list(range(16)),"factorial seeds")
            for arm in ("A","B"):
                ratios=[r[arm+"_ratio"] for r in block]
                lo,hi=bounded(ratios)
                factors_out.append(dict(panel=k[0],length=k[1],alphabet=k[2],first=k[3],lifetime=k[4],
                    arm=arm,median=median(ratios),second=lo,fifteenth=hi,unresolved=lo<=1<=hi))
        need(len(factors_out)==32,"incomplete factorial")
        save(output/"contrast.csv",factors_out)
    return rows
