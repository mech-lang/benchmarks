"""Matched lifetime protocol. Pass a pinned external plan hash to both collect and replay."""
from pathlib import Path
import argparse
import fcntl
import itertools
import json
from random import Random
import secrets
import statistics
import subprocess
import sys

from datasets import HERE, RECORDS, development, BRIEF_PINS
from streams import identity, packet
from record_io import load, canonical, read, same, need, inventory, sha
from build import sha as file_sha

PROTOCOL = "mechdeflate.matched.abba.v2"
ROTATION = (0,1,3,2)
ARMS = ("A","B","B","A")
ROLES = ("mech","mech","c","c")
CODES = ("paired.c","protocol.py","datasets.py","streams.py","build.py","run.py","report.py","holdout.py")


def sources():
    return {p.name:file_sha(p) for p in [*(HERE/f for f in CODES), RECORDS/"record_io.py", RECORDS/"historical.py", RECORDS/"draws.py"]}


def book(worker,pin):
    x=identity(worker,pin)
    return dict(identity=pin,digest=x["worker"],archive=x["archive"],size=x["size"])


def schedule(cases,seed):
    order=list(range(len(cases)))
    if not all(m.get("panel")=="holdout" for m in cases):
        Random(seed).shuffle(order)
    for visit,arm in enumerate(ARMS):
        seq=order if visit<2 else order[::-1]
        yield dict(visit=visit,arm=arm,entries=[
            dict(index=i, offset=(j+visit//2)%4,
                 rounds=4 if cases[i]["study"] in ("silesia","full") and
                 cases[i]["case"]!="x-ray" else 12)
            for j,i in enumerate(seq)])


def require_hex(value,n=64):
    need(type(value) is str and len(value)==n and all(c in "0123456789abcdef" for c in value),
         "invalid hex identifier")


def validate_worker(w):
    need(set(w)=={"identity","archive","digest","size"},"worker fields")
    for k in ("identity","archive","digest"):
        require_hex(w[k])
    need(type(w["size"]) is int and w["size"]>0,"invalid worker size")


def validate(plan,expected):
    same(set(plan.keys())=={"protocol","run","workers","generator","dataset","cold","seed","schedule","cases"},
         True,"plan fields")
    same(plan["protocol"],PROTOCOL,"plan version")
    same(plan["generator"],sources(),"changed measurement protocol")
    need(expected and len({canonical(m) for m in expected})==len(expected),"empty or duplicate inventory")
    same(plan["cases"],expected,"changed cases")
    same(plan["schedule"],list(schedule(expected,plan["seed"])),"changed order or repetitions")
    need(set(plan["workers"])=={"A","B"} and type(plan["cold"]) is bool,"run controls")
    require_hex(plan["run"])
    need(type(plan["seed"]) is int,"invalid seed")
    suite=plan["dataset"]
    if all(x.get("panel")=="holdout" for x in expected):
        need(type(suite) is dict and set(suite)=={"holdout","freeze","reference"},"challenge fields")
        for h in suite.values():
            require_hex(h)
    else:
        need(type(suite) is str and suite,"invalid study")
    for worker in plan["workers"].values():
        validate_worker(worker)


def freeze(folder,workers,rows,dataset,cold,seed):
    entries=[m for m,_,_ in rows]
    plan=dict(protocol=PROTOCOL,run=secrets.token_hex(32),workers=workers,generator=sources(),
              dataset=dataset,cold=cold,seed=seed,schedule=list(schedule(entries,seed)),cases=entries)
    validate(plan,entries)
    folder.mkdir()
    path=folder/"plan.json"
    path.write_text(canonical(plan)+"\n")
    return file_sha(path)


def invocations(plan, pin):
    for visit in plan["schedule"]:
        arm=visit["arm"]
        number=visit["visit"]
        if plan["cold"] and number<2:
            for e in visit["entries"]:
                for role in range(4):
                    yield f"cold-{arm}-{e['index']}-{role}",arm,"cold",[e],role
        yield f"visit-{number}-{arm}",arm,"paired",visit["entries"],0


def token(pin,name,worker):
    return sha(canonical([pin,name,worker]).encode())


def records(plan):
    return {arm:f"worker-{arm}.json" for arm in plan["workers"]}


def collect(folder,pin,groups,rows):
    plan=load(folder/"plan.json",pin)
    # One materialization of the byte strings for shuffled visits. Recheck each
    # input before sending and recheck the original generator during replay.
    entries=list(rows)
    validate(plan,[m for m,_,_ in entries])
    dest=folder/"raw"
    with (folder.parent/".matched.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        dest.mkdir()
        for arm,file in records(plan).items():
            path=groups[arm]/"identity.json"
            (dest/file).write_bytes(read(path,plan["workers"][arm]["identity"]))
        for name,arm,mode,items,role in invocations(plan,pin):
            binary=groups[arm]/"paired"
            worker=plan["workers"][arm]
            marker=token(pin,name,worker)
            same(file_sha(folder/"plan.json"),pin,"plan changed")
            same(file_sha(binary),worker["digest"],"changed worker")
            args=[str(binary.resolve()),mode,marker]
            with (dest/(name+".out")).open("xb") as out,(dest/(name+".err")).open("xb") as err:
                with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=out,stderr=err) as p:
                    try:
                        for x in items:
                            i=x["index"]
                            p.stdin.write(packet(*entries[i],i,x["offset"],x["rounds"],role))
                        p.stdin.close()
                        status=p.wait(timeout=3600)
                    except BaseException:
                        if p.poll() is None:
                            p.kill()
                        raise
            observed=file_sha(binary)
            receipt=dict(worker=worker,mode=mode,token=marker,status=status,post=observed,
                         stdout=file_sha(dest/(name+".out")),stderr=file_sha(dest/(name+".err")))
            (dest/(name+".json")).write_text(canonical(receipt)+"\n")
            same(observed,worker["digest"],"worker replaced")
            same(status,0,"process failed")
            need(not read(dest/(name+".err")),"worker diagnostics")
            if mode=="paired":
                print(name,receipt["stdout"],flush=True)
    validate(plan,[m for m,_,_ in entries])
    replay(folder,pin,[m for m,_,_ in entries])


def check_worker(raw,worker):
    r=load(raw,worker["identity"])
    same([r["worker"],r["size"],r["archive"]],
         [worker["digest"],worker["size"],worker["archive"]],"worker identity")


def take(lines,prefix,count):
    try:
        line=next(lines)
    except StopIteration:
        raise ValueError("missing "+prefix) from None
    need(line.startswith(prefix+" "),"expected "+prefix)
    fields=line[len(prefix):].split(" ")
    need(len(fields)==count+1,"wrong counters")
    need(all(s.isascii() and s.isdecimal() and str(int(s))==s and 0<=int(s)<2**63 for s in fields[1:]),
         "invalid counters")
    values=tuple(map(int,fields[1:]))
    # CPU clocks can quantize a whole batch to zero. Elapsed batches,
    # thread snapshots and cold peak RSS must be positive.
    need(all(x>0 for x in values[:-2]) and values[-1]>0,"invalid counters")
    return values


def check_output(lines,when,role,m):
    size,digest=m[ROLES[role]]
    same(next(lines,None),f"{when} {role} {m['result_capacity']} {size} {digest}","body or capacity")


def parse(raw,marker,mode,cases,items,role):
    need(raw.endswith(b"\n") and b"\r" not in raw,"incomplete output")
    lines=iter(raw[:-1].decode("ascii").split("\n"))
    same(next(lines,None),f"run {marker} {mode}","run identity")
    for x in items:
        i,offset,rounds=x["index"],x["offset"],x["rounds"]
        m=cases[i]
        stamp="case "+" ".join(map(str,[i,m["level"],offset,rounds,m["input_bytes"],m["prefix_bytes"],
                                     m["capacity"],m["result_capacity"],m["input_sha256"],m["prefix_sha256"]]))
        same(next(lines,None),stamp,"case identity")
        if mode=="cold":
            size=m[ROLES[role]][0]+m["prefix_bytes"]
            ns,rss,cpu,threads=take(lines,f"first {role} {size}",4)
            check_output(lines,"post",role,m)
            yield i,role,ns,rss,cpu,threads
        else:
            for actor in range(4):
                check_output(lines,"pre",actor,m)
            n=max(1,min(512,32768//(m["input_bytes"]+1)))
            blocks=[]
            for r in range(rounds):
                block={}
                for pos,k in enumerate(ROTATION):
                    a=(k+r+offset)%4
                    total=(m[ROLES[a]][0]+m["prefix_bytes"])*n
                    ns,cpu,threads=take(lines,f"batch {r} {pos} {a} {n} {total}",3)
                    block[a]=(pos,ns/n,cpu,threads,ns,n)
                blocks.append(block)
            if 0<m["input_bytes"]<=8:
                sizes=[]
                for actor in range(4):
                    parts=next(lines,"").split(" ")
                    cap=max(m["capacity"],m["prefix_bytes"]+m["input_bytes"]+4)
                    same(parts[:3],["short",str(actor),str(cap)],"short identity")
                    need(len(parts)==5 and parts[3].isascii() and parts[3].isdecimal()
                         and 0<int(parts[3])<=cap-m["prefix_bytes"],"short size")
                    require_hex(parts[4])
                    if actor%2:
                        same(parts[3:],previous,"short stream mismatch")
                    previous=parts[3:]
                    sizes.append(int(parts[3]))
                for r,block in enumerate(blocks):
                    for j in range(4):
                        a=(j+r+offset)%4
                        total=256*(sizes[a]+m[ROLES[a]][0]+2*m["prefix_bytes"])
                        for z in range(2):
                            alt=(z+r+offset)%2
                            block[a,alt]=take(lines,f"length {r} {a} {alt} {total}",3)
            for r,block in enumerate(blocks):
                yield i,r,block
            for actor in range(4):
                check_output(lines,"post",actor,m)
        same(next(lines,None),stamp,"borrowed input or prefix changed")
    need(next(lines,None) is None,"extra rows")


def replay(folder,pin,expected):
    plan=load(folder/"plan.json",pin)
    validate(plan,expected)
    raw=folder/"raw"
    names=set()
    visits=[]
    cold={}
    for arm,file in records(plan).items():
        names.add(file)
        check_worker(raw/file,plan["workers"][arm])
    for name,arm,mode,items,role in invocations(plan,pin):
        worker=plan["workers"][arm]
        marker=token(pin,name,worker)
        names.update(name+extension for extension in (".out",".err",".json"))
        data=read(raw/(name+".out"))
        need(not read(raw/(name+".err")),"nonempty stderr")
        same(load(raw/(name+".json")),dict(worker=worker,mode=mode,token=marker,status=0,
             post=worker["digest"],stdout=sha(data),stderr=sha(b"")),"receipt")
        parsed=list(parse(data,marker,mode,expected,items,role))
        if mode=="cold":
            (i,actor,t,rss,cpu,threads),=parsed
            cold[arm,i,actor]=(t,rss,cpu,threads)
        else:
            visit=[[] for m in expected]
            for i,r,block in parsed:
                same(r,len(visit[i]),"round")
                visit[i].append(block)
            visits.append(visit)
    inventory(raw,names)
    same(len(cold),8*len(expected) if plan["cold"] else 0,"isolated calls")
    return visits,cold
