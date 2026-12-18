"""Reconstruct side effects for every case, including direction and visit disagreements."""
import csv
from pathlib import Path
from statistics import median

def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))

def save(p,rows):
    if not rows:
        raise ValueError(str(p))
    with p.open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def run(root,dest):
    probes=read(root/"probes/checks.csv")
    aa=read(root/"control.csv")
    trace=read(root/"first-access.csv")
    activity={(r["study"],r["case"],r["bytes"]):r["first"] for r in trace}
    if len(activity)!=261:
        raise ValueError("wrong probe inventory")
    dest.mkdir()
    data=[]
    stats=[]
    for tag in ["first","second"]:
        rows=read(root/(tag+"-report")/"cases.csv")
        if len(rows)!=546 or len(probes)!=273 or len(aa)!=498:
            raise ValueError("incomplete review data")
        group={}
        for i,r in enumerate(rows):
            d=probes[i//2]
            if (r["index"],r["input_sha256"],r["prefix_sha256"],r["case"])!=(d["id"],d["input_sha256"],d["prefix_sha256"],d["name"]):
                raise ValueError("order mismatch")
            identical=""
            if i<len(aa):
                v=aa[i]
                if any(r[k]!=v[k] for k in ("index","policy","case","input_sha256","prefix_sha256")):
                    raise ValueError("wrong control")
                identical=v["B_over_A"]
            def calls(arm):
                return tuple(int(d[arm+"calls"+str(j)]) for j in range(3))
            a,b=calls("A"),calls("B")
            if a[0] and not any(b):
                kind="suppressed"
            elif a[0] and b[0] and a[2] and b[2]:
                kind="both span three pages"
            elif a==b:
                kind="other unchanged counts"
            else:
                kind="other changed counts"
            flags=[k for k in ["B_slower","B_tied","B_unresolved","B_order_split","B_visit_split","flipped_loss","regression"] if r[k]=="True"]
            if float(r["B_lower"])>float(r["A_upper"]):
                flags.append("normalized intervals separated adversely")
            item=dict(run=tag,group=kind,old_pins=sum(a),new_pins=sum(b),identical_control_ratio=identical,flags=" | ".join(flags),**r)
            data.append(item)
            names=["all",kind,r["panel"],"study "+r["study"]]
            if r["study"]=="size":
                names.append("size "+r["input_bytes"])
            if r["panel"]=="main" and activity[r["study"],r["case"],r["input_bytes"]]:
                names.append("prior deferred starts")
            for name in names:
                group.setdefault((name,r["policy"]),[]).append(item)
        for (k,policy),g in sorted(group.items()):
            def med(key):
                return median(float(r[key]) for r in g)
            def win(key):
                return sum(float(r[key])<1 for r in g)
            def flag(key):
                return sum(r[key]=="True" for r in g)
            controls=[float(r["identical_control_ratio"]) for r in g if r["identical_control_ratio"]]
            stats.append(dict(run=tag,group=k,policy=policy,n=len(g),old_wins=win("A_ratio"),new_wins=win("B_ratio"),
                both_orders=sum(max(float(r["B_mech_first"]),float(r["B_c_first"]))<1 for r in g),
                gains=sum(float(r["A_ratio"])>=1 and float(r["B_ratio"])<1 for r in g),
                losses=flag("flipped_loss"),slower_than_old=flag("regression"),split_order=flag("B_order_split"),
                split_visit=flag("B_visit_split"),uncertain=flag("B_unresolved"),median_change=med("B_over_A"),
                median_C_change=med("C_over_C"),
                summed_change=sum(float(r["B_mech_ns"]) for r in g)/sum(float(r["A_mech_ns"]) for r in g),
                summed_C=sum(float(r["B_c_ns"]) for r in g)/sum(float(r["A_c_ns"]) for r in g),identical_n=len(controls),median_identical=median(controls) if controls else ""))
    paired=list(zip(data[:546],data[546:],strict=True))
    for x,y in paired:
        if any(x[k]!=y[k] for k in ["index","policy","input_sha256","prefix_sha256"]):
            raise ValueError("mismatched repeat")
        for r in (x,y):
            r["loss_both_passes"]=all(t["flipped_loss"]=="True" for t in (x,y))
            r["adverse_separation_both"]=all(float(t["B_lower"])>float(t["A_upper"]) for t in (x,y))
            r["slower_both_halves_both_passes"]=all(min(float(t["early_change"]),float(t["late_change"]))>1 for t in (x,y))
    save(dest/"groups.csv",stats)
    observed=[]
    for tag in ("first","second"):
        focus={int(r["index"]):r["case"] for r in data if r["run"]==tag and r["group"]=="suppressed"}
        for visit,arm in enumerate("ABBA"):
            src=root/tag/"raw"/f"visit-{visit}-{arm}.out"
            case=None
            with src.open() as f:
                for line in f:
                    if line.startswith("case "):
                        case=focus.get(int(line.split()[1]))
                    if case and line.startswith("batch "):
                        block,order,actor,calls,length,ns=map(int,line.split()[1:])
                        observed.append(dict(run=tag,case=case,arm=arm,visit=visit,block=block,position=order,
                            library=("mech","c")[actor//2],policy=("reuse","fresh")[actor%2],calls=calls,batch_output_bytes=length,ns=ns,ns_per_call=ns/calls))
    if len(observed)!=len(focus)*2*4*12*4:
        raise ValueError("wrong number of observed blocks")
    save(dest/"suppressed.csv",observed)
    save(dest/"changes.csv",data)
    save(dest/"exceptions.csv",[r for r in data if r["flags"]])
    for k in ["loss_both_passes","adverse_separation_both","slower_both_halves_both_passes"]:
        print(k,sum(x[k] for x,y in paired))
    for r in data:
        if r["group"]=="suppressed":
            print(r["run"],r["case"],r["policy"],*(f"{float(r[k]):.5f}" for k in ("A_mech_ns","B_mech_ns","B_over_A","B_ratio","B_mech_first","B_c_first","B_upper","C_over_C")))

if __name__=="__main__":
    import sys
    run(*(Path(k) for k in sys.argv[1:]))

