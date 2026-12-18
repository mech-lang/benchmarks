"""Build pinned inventories independently of the worker. No timing in this file."""
from pathlib import Path
from random import Random
import runpy
import sys

HERE = Path(__file__).resolve().parent
RECORDS = HERE.parent / "records"
sys.path.insert(0,str(RECORDS))
from historical import GENERATED, PUBLISHED
from record_io import load, need, read, same, sha, table
import draws

BRIEF_PINS = dict(zip(("inputs.py","draws.json","comparisons.csv"),(
    "3a8072443dc43601b2696aeec8ca486e4b51f2315f5dc424551f20150605e11d",
    "8c3f29e911e2e28a07b31968e481c2301d4f42fca6ffc7fd6ef0eabc03fdbb16",
    "7152f1425f78e33f4b4f18631bdc1e81820560c1e980342c92f42bf15c7ef16a"),strict=True))
SEEDS = {6:"ca20ce8e93f082f4e30b724a0d02d1968d303914c3e6e8d2",
         12:"2c19df4486ef7bded045ec48f760e4a3eb3df1d0739b26d3"}


def describe(level, panel, study, case, src, pre, cap):
    need(level in (6,12) and len(pre)<=cap<=134217728 and len(pre)<=65536
         and len(src)<=67108864, "driver bounds")
    # Bound used by both implementations. Keep the loan and result capacities separate.
    result = max(cap,len(pre)+len(src)+5*max(1,(len(src)+4999)//5000))
    return dict(level=level, panel=panel, study=study, case=case,
                input_bytes=len(src), prefix_bytes=len(pre), capacity=cap, result_capacity=result,
                input_sha256=sha(src), prefix_sha256=sha(pre))


def development(brief, stage):
    for file, digest in BRIEF_PINS.items():
        read(brief/file,digest)
    known = runpy.run_path(str(brief/"inputs.py"))["generated"]()
    fixture = load(stage/"fixtures.json")
    local = {x["name"]:x for x in fixture}
    need(len(local)==len(fixture)==81,"fixture manifest")
    srcs = table(brief/"comparisons.csv",BRIEF_PINS["comparisons.csv"])
    pub = {(r['level'],r['group'],r['case']):r for r in table(RECORDS/"published.csv",PUBLISHED)}
    fields = ("panel","level","study","case","input_bytes","prefix_bytes","capacity","input_sha256",
              "prefix_sha256","mech_bytes","mech_sha256","c_bytes","c_sha256")
    grouped = {}
    for r in srcs:
        key = tuple(r[k] for k in fields[:5])
        pair = grouped.setdefault(key,{})
        need(r['policy'] not in pair,"duplicate lifetime")
        pair[r['policy']] = tuple(r[k] for k in fields)
    need(len(grouped)==619 and len(srcs)==1238,"inventory coverage")
    for i,(key,pair) in enumerate(sorted(grouped.items())):
        need(set(pair)=={'reuse','fresh'} and pair['reuse']==pair['fresh'],"lifetime mismatch")
        panel,lv,study,name,length = key
        r = dict(zip(fields,pair["reuse"],strict=True))
        n=int(length)
        if (study,name) in known:
            data,pre = known[study,name]
        elif study=="fixtures":
            data,pre = (read(Path(local[name][k])) for k in ("input","prefix"))
        else:
            need(study in ("size","excerpts","silesia"),"unknown group")
            path=stage/"silesia"/name
            with path.open("rb") as f:
                if study!="silesia":
                    f.seek(path.stat().st_size//2-65536)
                data = f.read() if study=="silesia" else f.read(n)
            pre=b""
        meta=describe(int(lv),panel,study,name,data,pre,int(r['capacity']))
        for tag in ("input","prefix"):
            for suffix in ("_bytes","_sha256"):
                field=tag+suffix
                same(str(meta[field]),r[field],f"{name} {field}")
        for actor in ("mech","c"):
            meta[actor] = [int(r[actor+"_bytes"]),r[actor+"_sha256"]]
        if study in ("fixtures","silesia") and panel=="main":
            ref=pub.pop((lv,study,name))
            for actor in ("mech","c"):
                same(meta[actor],[int(ref[actor+"_bytes"]),ref[actor+"_sha"]],"published stream")
            same([r['input_sha256'],r['prefix_sha256']],[ref['source'],ref['prefix']],"published input")
        yield meta,data,pre
    need(not pub,"missing published rows")


def generated(seeds=SEEDS, frozen=True):
    refs = iter(table(RECORDS/"generated.csv",GENERATED)) if frozen else None
    capacities = table(RECORDS/"mech-capacities.csv",
        "35d6fc45543c9ae64eafa881bacedcedd5753ad14a32f7797ecccb3ff83cb290") if frozen else []
    pre = bytes.fromhex("00cafeff37")
    for lv in (6,12):
        count=0
        for i,(kind,data) in enumerate(draws.cases(seeds[lv])):
            meta=describe(lv,"known" if frozen else "holdout","draw",str(i)+"-"+kind,data,pre,5)
            if frozen:
                c=capacities[count + (0 if lv==6 else 415)]
                same((c["level"],c["index"]),(str(lv),str(i)),"reference capacity key")
                meta["result_capacity"]=int(c["capacity"])
                r=next(refs)
                same([r['level'],r['index'],r['kind'],r['length'],r['input']],
                     [str(lv),str(i),kind,str(len(data)),sha(data)],"old draw")
                meta['mech']=[int(r['body_bytes']),r['expected_body']]
            count+=1
            yield meta,data,pre
        need(count==415,"generated coverage")
    if frozen:
        need(next(refs,None) is None,"extra draws")


def contrast(seeds):
    need(len(set(seeds))==len(seeds)==17,"independent seeds")
    rows=[]
    for i,seed in enumerate(seeds[:-1]):
        rng=Random(seed)
        x,y,pre = rng.randbytes(14000),rng.randbytes(14000),rng.randbytes(9)
        for n in (14000,28000):
            for alphabet in (8,32):
                a=bytes(v%alphabet for v in x[:n//2])
                b=bytes(v|128 for v in y[:n//2])
                for order,data in (("high",b+a),("low",a+b)):
                    label=f"{i}-{n}-{alphabet}-{order}"
                    rows.append((describe(12,"holdout","contrast",label,data,pre,2*n+512),data,pre))
    need(len({m["input_sha256"] for m,_,_ in rows})==128,"reused input")
    Random(seeds[-1]).shuffle(rows)
    yield from rows
