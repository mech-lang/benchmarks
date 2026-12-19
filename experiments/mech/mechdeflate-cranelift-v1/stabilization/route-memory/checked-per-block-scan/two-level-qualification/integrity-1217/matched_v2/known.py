"""One entry point for the frozen 619-case crossover, including before/after streams."""
import argparse
from pathlib import Path
import seal
from record_io import read
from protocol import book, freeze, collect, load, same, need, inventory
from datasets import development, generated
from run import stream_check
from report import report


def run(a):
    data=seal.verify(a.freeze,a.freeze_pin)
    workers={k:data["workers"][k] for k in "AB"}
    roots={"A":a.a,"B":a.b}
    def known():
        return development(a.brief,a.stage)
    suite="known-"+a.freeze_pin
    matched=a.folder/"matched"
    if a.action=="plan":
        a.folder.mkdir()
        print(freeze(matched,workers,known(),suite,True,12172026))
        return
    need(a.pin,"supply the independent plan pin")
    plan=load(matched/"plan.json",a.pin)
    same([plan["dataset"],plan["cold"],plan["seed"],plan["workers"]],
         [suite,True,12172026,workers],"wrong crossover")
    def streams(side,make=False):
        base=a.folder/side
        if make:
            base.mkdir()
        files=[]
        for k,w in workers.items():
            root=roots[k]
            if make:
                same(book(root,w["identity"]),w,"wrong consumer")
            for part,source,actors,keep in [("published",known,("mech","c"),False),
                                            ("draw",generated,("mech",),True)]:
                dest=base/(k+"-"+part)
                if make:
                    stream_check("capture",root,w["identity"],source,dest,actors,keep)
                else:
                    check_offline(dest,w,source,actors,keep)
                files.append(dest.name)
        inventory(base,files)
    if a.action=="before":
        streams("before",True)
    elif a.action=="collect":
        streams("before")
        for k,w in workers.items():
            same(book(roots[k],w["identity"]),w,"changed worker")
        collect(matched,a.pin,roots,known())
    elif a.action=="after":
        streams("after",True)
    else:
        for side in ("before","after"):
            streams(side)
        inventory(a.folder,["before","matched","after",".matched.lock"])
        need(not read(a.folder/".matched.lock"),"unexpected lock contents")
        report(matched,a.pin,[m for m,_,_ in known()],a.out)


def check_offline(folder,w,source,actors,keep):
    from streams import replay
    for actor in actors:
        replay(folder/actor,source(),dict(w,worker=w["digest"]),w["identity"],actor,keep)
    inventory(folder,list(actors))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("plan","before","collect","after","replay"))
    for key in ("freeze","freeze_pin","brief","stage","folder"):
        p.add_argument(key,type=str if key=="freeze_pin" else Path)
    for key in ("a","b","out"):
        p.add_argument("--"+key,type=Path)
    p.add_argument("--pin")
    run(p.parse_args())
