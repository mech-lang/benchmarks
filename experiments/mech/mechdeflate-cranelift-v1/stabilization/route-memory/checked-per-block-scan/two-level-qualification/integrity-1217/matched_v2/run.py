"""Freeze, collect, then replay one external, matched A–B–B–A panel."""
import argparse
from pathlib import Path
from datasets import development, generated, HERE, RECORDS
from protocol import book, freeze, collect, replay, load, same, need, sources
from streams import capture, identity, replay as replay_streams
from record_io import canonical, read, sha
from report import report

def panel(brief,stage,study):
    n=0
    for m,s,p in development(brief,stage):
        if study=="structural":
            if m["panel"]!="main" or m["study"]!="fixtures" or m["case"] not in ("empty","one-stored","reymont-prefix-1024"):
                continue
        elif study=="mixed":
            if m["level"]!=12 or m["study"]!="contrast":continue
        elif study=="small":
            if m["panel"]!="main" or m["study"]!="fixtures": continue
        elif study=="routing":
            if m["level"]!=6 or m["study"] not in ("size","excerpts","synthetic"):continue
        elif study!="known":
            raise ValueError("panel")
        n+=1
        yield m,s,p
    same(n,dict(structural=6,mixed=128,small=162,routing=168,known=619)[study],"panel coverage")


def stream_check(action,subject,pin,source,dest,actors,keep):
    if action=='capture':
        dest.mkdir()
    for actor in actors:
        out=dest/actor
        if action=='capture':
            capture(subject,pin,source(),out,actor,keep)
        replay_streams(out,source(),identity(subject,pin),pin,actor,keep)
    same(sorted(f.name for f in dest.iterdir()),sorted(actors),"extra stream sets")


def execute(a,rows,suite):
    if a.action in ("capture","streams"):
        need(a.b and a.id_b,"specify a worker and independent identity pin")
        return stream_check(a.action,a.b,a.id_b,rows,a.folder,("mech","c"),a.save)
    if a.action=="plan":
        need(a.a and a.b and a.id_a and a.id_b,"both workers and independent pins required")
        workers={k:book(x,h) for k,x,h in (("A",a.a,a.id_a),("B",a.b,a.id_b))}
        print(freeze(a.folder,workers,rows(),suite,a.cold,a.order))
        return
    need(a.pin,"supply plan hash from outside the archive")
    plan=load(a.folder/"plan.json",a.pin)
    same(plan["dataset"],suite,"wrong inventory")
    if a.action=="collect":
        need(a.a and a.b,"supply both pinned workers")
        for k,x in (("A",a.a),("B",a.b)):
            same(book(x,plan["workers"][k]["identity"]),plan["workers"][k],"changed worker")
        collect(a.folder,a.pin,{"A":a.a,"B":a.b},rows())
    else:
        cases=[m for m,_,_ in rows()]
        if a.out:
            report(a.folder,a.pin,cases,a.out)
        else:
            replay(a.folder,a.pin,cases)
        print("matched replay",len(cases),"cases",a.pin)


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("plan","collect","replay","capture","streams"))
    p.add_argument("folder",type=Path)
    for arm in ("a","b"):
        p.add_argument("--"+arm,type=Path,help="Directory with paired worker and link map")
        p.add_argument("--id-"+arm,help="Independent SHA-256 for the worker receipt")
    p.add_argument("--cold",action="store_true",help="Add first-call and RSS observations in isolated processes")
    p.add_argument("--save",action="store_true",help="Retain exact stream frames")
    p.add_argument("--order",type=int,default=12172026)
    p.add_argument("--pin",help="Original SHA-256 of plan.json")
    p.add_argument("--out",type=Path,help="New directory for regenerated tables")
    return p


if __name__=="__main__":
    p=parser()
    p.add_argument("brief",type=Path)
    p.add_argument("stage",type=Path)
    p.add_argument("--study",choices=("known","structural","mixed","small","routing","draws"),default="known")
    a=p.parse_args()
    if a.study=="draws":
        need(a.action in ("capture","streams"),"415 per level are stream checks only")
        stream_check(a.action,a.b,a.id_b,generated,a.folder,("mech",),True)
    else:
        execute(a,lambda:panel(a.brief,a.stage,a.study),a.study)
