"""Reference, timing and replay are separate. Never infer expectations from a candidate."""
import argparse
from pathlib import Path
import struct
import json

import holdout
import seal
from record_io import same, read, sha, load, need, inventory, canonical
from streams import identity, capture, replay as check_streams
from protocol import freeze, collect, book, replay
from report import report


def capacity(m,cap):
    # The old Level 6 writer can reserve the smaller exact stored-block envelope.
    acceptable={m["result_capacity"]}
    if m["study"]=="draw" and m["level"]==6:
        n=m["input_bytes"]
        acceptable.add(m["prefix_bytes"]+n+5*(n//65535+1))
    need(cap in acceptable,"unrecognized reference allocation")
    return dict(m,result_capacity=cap)


def addressed(rows,folder):
    for i,(m,s,p) in enumerate(rows):
        with (folder/f"{i}.raw").open("rb") as f:
            _,cap=struct.unpack("<QQ",f.read(16))
        yield capacity(m,cap),s,p


def numbered(rows,include_draws):
    for m,s,p in rows:
        if include_draws or m["study"]!="draw":
            yield m,s,p


def provenance(a,workers):
    return dict(freeze=a.freeze_pin,review=a.review_pin,reference=workers["R"],
                rows={k:sha(read(a.ref/k/"rows.jsonl")) for k in ("mech","c")})


def reference(a,workers,rows):
    w=workers["R"]
    pin=w["identity"]
    def source(actor):
        return numbered(rows(),actor=="mech")
    if a.action=="reference":
        same(book(a.r,pin),w,"unfrozen peer")
        a.ref.mkdir()
        for actor in ("mech","c"):
            capture(a.r,pin,source(actor),a.ref/actor,actor,True,
                    reference_capacity=capacity if actor=="mech" else None)
        (a.ref/"index.json").write_text(canonical(provenance(a,workers))+"\n")
        a.reference_pin=sha(read(a.ref/"index.json"))
    need(a.reference_pin,"supply external reference receipt digest")
    inventory(a.ref,["mech","c","index.json"])
    same(load(a.ref/"index.json",a.reference_pin),provenance(a,workers),"reference custody")
    # The signed worker identity is sufficient during archive replay.
    for actor in ("mech","c"):
        check_streams(a.ref/actor,addressed(source(actor),a.ref/actor),dict(w,worker=w["digest"]),pin,actor,True)
    if a.action=="reference":
        print(a.reference_pin,flush=True)


def pinned(rows,ref,include_draws):
    # Read only after reference hash, inventory, prefix, stream and case checks.
    c=iter(read(ref/"c"/"rows.jsonl").splitlines())
    mrows=read(ref/"mech"/"rows.jsonl").splitlines()
    for (m,s,p),line in zip(rows,mrows,strict=True):
        rec=json.loads(line)
        fresh=dict(capacity(m,rec["capacity"]),mech=rec["body"])
        if m["study"]!="draw":
            fresh["c"]=json.loads(next(c))["body"]
            yield fresh,s,p
        elif include_draws:
            yield fresh,s,p
    need(next(c,None) is None,"trailing reference")


def run(a):
    workers=seal.verify(a.freeze,a.freeze_pin)["workers"]
    def rows():
        return holdout.check(a.files,a.freeze_pin,a.review,a.review_pin)
    reference(a,workers,rows)
    if a.action=="reference":return
    if a.action in ("before","after","streams"):
        need(a.action!="streams" or a.side,"select the original phase")
        side=a.side if a.action=="streams" else a.action
        phase=a.folder/side
        if a.action!="streams":phase.mkdir()
        for arm in "AB":
            w=workers[arm]
            for actor in ("mech","c"):
                def cases():
                    return pinned(rows(),a.ref,actor=="mech")
                output=phase/(arm+"-"+actor)
                if a.action!="streams":
                    work=getattr(a,arm.lower())
                    same(book(work,w["identity"]),w,"wrong stream worker")
                    capture(work,w["identity"],cases(),output,actor,True)
                check_streams(output,cases(),dict(w,worker=w["digest"]),w["identity"],actor,True)
        inventory(phase,["A-mech","A-c","B-mech","B-c"])
        return
    suite=dict(holdout=a.review_pin,freeze=a.freeze_pin,reference=a.reference_pin)
    directory=a.folder/"matched"
    def timed():
        return pinned(rows(),a.ref,False)
    if a.action=="plan":
        a.folder.mkdir()
        print(freeze(directory,{k:workers[k] for k in "AB"},timed(),suite,True,0))
        return
    need(a.pin,"supply frozen plan hash")
    plan=load(directory/"plan.json",a.pin)
    same(plan["dataset"],suite,"challenge identity")
    same(plan["workers"],{k:workers[k] for k in "AB"},"wrong workers")
    same([plan["cold"],plan["seed"]],[True,0],"protocol")
    if a.action=="collect":
        run(argparse.Namespace(**{**vars(a),"action":"streams","side":"before"}))
        collect(directory,a.pin,{"A":a.a,"B":a.b},timed())
    else:
        for k in ("before","after"):
            run(argparse.Namespace(**{**vars(a),"action":"streams","side":k}))
        report(directory,a.pin,[m for m,_,_ in timed()],a.out)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("reference","plan","before","collect","after","replay","streams"))
    for k in ("freeze","freeze_pin","review","review_pin","files","ref","folder"):
        p.add_argument(k,type=str if k.endswith("pin") else Path)
    for k in ("a","b","r","out"):
        p.add_argument("--"+k,type=Path)
    p.add_argument("--reference-pin")
    p.add_argument("--pin")
    p.add_argument("--side",choices=("before","after"))
    run(p.parse_args())
