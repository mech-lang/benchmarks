"""Reviewer-only draw after the two-level candidate and evaluation protocol have been frozen."""
import argparse
import json
import secrets
from pathlib import Path
from random import Random

from datasets import HERE, RECORDS, SEEDS, contrast, describe, generated
from record_io import canonical, need, read, same, sha, load, table


def generator():
    return {p.name:sha(read(p)) for p in (Path(__file__),HERE/"datasets.py",
                                          RECORDS/"draws.py", RECORDS/"record_io.py")}


def choices(root, seeds):
    # Primary, balanced contrast using exactly the factor design in MIXED-PLAN.
    yield from contrast(seeds["contrast"])
    # Separate stream challenge and exploratory cases.
    yield from generated({lv:seeds["draw"+str(lv)] for lv in (6,12)},False)
    rng=Random(seeds["extras"])
    for i in range(32):
        n=rng.randrange(3000,70000)
        cut=rng.randrange(n//8,n*7//8)
        k=rng.randrange(3,84)
        overlap=rng.randrange(0,k+1)
        x=rng.randbytes(cut)
        y=rng.randbytes(n-cut)
        a=bytes(v%k for v in x)
        b=bytes(k-overlap+(v%137) for v in y)
        if i%4==1:
            period=rng.randrange(1,357)
            a=(a[:period]*(len(a)//period+1))[:len(a)]
        if i%4==2:
            b=y
        s=a+b if rng.getrandbits(1) else b+a
        p=rng.randbytes(rng.randrange(1,130))
        for level in (6,12):
            yield describe(level,"holdout","variation",f"{i}-{cut}-{k}-{overlap}",s,p,2*n+512),s,p
    for j,path in enumerate(sorted(root.iterdir())):
        data=read(path)
        need(1050000<=len(data)<=67108864, "reviewer file must be 1,050,000 to 67,108,864 bytes")
        for level in (6,12):
            yield describe(level,"holdout","full",str(j),data,b"",len(data)*5//4+1024),data,b""
        for boundary in (65536,131072,262144,1048576):
            for sign in (-1,1):
                n=boundary+sign*rng.randrange(2,1025)
                at=rng.randrange(len(data)-n+1)
                s=data[at:at+n]
                p=rng.randbytes(rng.randrange(2,116))
                yield describe(6,"holdout","neighbor",f"{j}-{boundary}-{at}",s,p,2*n+512),s,p


def derive(files,seal,seeds):
    same(sorted(seeds),["contrast","draw12","draw6","extras"],"seed roles")
    values=seeds["contrast"]+[seeds["draw6"],seeds["draw12"],seeds["extras"]]
    need(len(set(values))==len(values)==20 and not set(values).intersection(SEEDS.values()),
         "non-independent draw")
    for v in values:
        need(len(v)==64 and bytes.fromhex(v).hex()==v,"invalid seed")
    full=[sha(read(f)) for f in sorted(files.iterdir())]
    known={r["source"] for r in table(RECORDS/"published.csv")}
    need(len(set(full))==len(full)>0 and not known.intersection(full),"supply distinct unseen full files")
    cases=[m for m,_,_ in choices(files,seeds)]
    need(len(cases)==1022+10*len(full),"holdout inventory")
    return dict(protocol="mechdeflate.reviewer.v1",freeze=seal,generator=generator(),
                seeds=seeds,files=full,rows=cases)



def check(files,seal,manifest,pin):
    expected=load(manifest,pin)
    same(derive(files,seal,expected["seeds"]),expected,"reviewer draw identity")
    return choices(files,expected["seeds"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("freeze",type=Path,help="Frozen evaluation plan received separately")
    p.add_argument("sha256",help="Independently agreed SHA-256 of that plan")
    p.add_argument("files",type=Path,help="Directory of unseen full files, unmodified and in stable name order")
    p.add_argument("output",type=Path)
    a=p.parse_args()
    from seal import verify
    verify(a.freeze,a.sha256)
    with a.output.open("x") as f:
        seeds={k:secrets.token_hex(32) for k in ("draw6","draw12","extras")}
        seeds["contrast"]=[secrets.token_hex(32) for _ in range(17)]
        frozen=derive(a.files,a.sha256,seeds)
        f.write(canonical(frozen)+"\n")
    print(len(frozen["rows"]),"case identities")
    print("Send this digest to the verifier separately",sha(read(a.output)))
