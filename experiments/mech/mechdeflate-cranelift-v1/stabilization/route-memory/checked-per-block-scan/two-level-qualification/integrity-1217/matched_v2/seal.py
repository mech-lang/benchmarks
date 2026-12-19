"""Freeze comparison identities before the reviewer chooses files or seeds."""
import argparse
import platform
from pathlib import Path
import subprocess
import sys

from holdout import generator
from protocol import book, sources, require_hex, validate_worker
from build import PINS
from record_io import canonical, load, need, sha, read, same
from datasets import HERE, BRIEF_PINS, RECORDS

PROTOCOL="mechdeflate.freeze.v2"
ORIGINAL="e7d2b38ab863f40cba50a652f6eb6249df5fe217db6bcbc38aaf9643f3d185f4"
REFERENCE="ba448d2a18566cbe85970f01ecfd263c3933cc92599d9a9ea0ef281b608e2a8d"

def policy():
    return dict(
        comparisons="All 619 development entries, fresh 16x8 contrast and every exploratory case",
        lifetimes=["reuse","fresh"], orders=["mech_first","c_first"],
        blocks="12 rounds per visit, 4 on full files except x-ray. Four actor positions rotate.",
        statistic="ratio of pooled visit medians, all visit and execution order splits visible",
        uncertainty="descriptive matched block bootstrap, factorial second and fifteenth only across 16 seeds",
        cold="separate once per actor, policy, case, build in a new process, isolated process peak RSS",
        streams="both actors before and after, 415 additional paired stream comparisons per level",
        stop="one A-B-B-A per panel, no selection. Retain all failures. New tuning retires all draws.",
        holdout="reviewer files and fresh seeds, ordered by reviewer manifest, then reverse in second half")

def programs():
    names=["seal.py","unseen.py","known.py"]
    return dict(sources(),**{n:sha(read(HERE/n)) for n in names},
                **{n:sha(read(RECORDS/n)) for n in ("generated.csv","published.csv","mech-capacities.csv")})

def checkout(path,build=False):
    def git(*args):
        return subprocess.check_output(["git","-C",str(path),*args],text=True).strip()
    need(not git("status","--porcelain","--untracked-files=no"),"tracked changes in candidate checkout")
    extra=git("ls-files","--others","--exclude-standard","-z").split(chr(0))
    need(all(not name or (build and name.startswith("target-closeout/")) for name in extra),
         "unexpected untracked files in candidate checkout")
    return git("rev-parse","HEAD")

def freeze(mech,bench,workers,archive,plan,cli):
    need(HERE.is_relative_to(bench.resolve()),"run from frozen benchmark checkout")
    same(workers["A"]["archive"],ORIGINAL,"wrong before")
    same(workers["B"]["archive"],sha(read(archive)),"wrong after")
    same(workers["R"]["archive"],REFERENCE,"wrong independent stream reference")
    return dict(protocol=PROTOCOL,mech=checkout(mech,True),bench=checkout(bench),
                generator=generator(),programs=programs(),workers=workers,
                command_plan=sha(read(plan)),archive=workers["B"]["archive"],cli=sha(read(cli)),
                peer_inputs=BRIEF_PINS,machine=platform.platform()+" "+subprocess.check_output(
                    ["sysctl","-n","machdep.cpu.brand_string"],text=True).strip(),python=sys.version,
                policy=policy())

def verify(path,pin):
    sealed=load(path,pin)
    need(set(sealed)==set("protocol mech bench generator programs workers command_plan archive cli peer_inputs machine python policy".split()),"freeze fields")
    need(set(sealed["workers"])==set("ABR"),"candidate arms")
    for key in ("mech","bench"):
        require_hex(sealed[key],40)
    for key in ("command_plan","archive","cli"):
        require_hex(sealed[key])
    for key in ("machine","python"):
        need(isinstance(sealed[key],str) and sealed[key].strip(),"missing host information")
    same(sealed["peer_inputs"],BRIEF_PINS,"reviewed data")
    for w in sealed["workers"].values():
        validate_worker(w)
    same(sealed["protocol"],PROTOCOL,"freeze")
    same(sealed["generator"],generator(),"generator")
    same(sealed["programs"],programs(),"programs")
    same(sealed["policy"],policy(),"policy")
    same(sealed["workers"]["A"]["archive"],ORIGINAL,"before")
    same(sealed["workers"]["R"]["archive"],REFERENCE,"reference")
    same(sealed["workers"]["B"]["archive"],sealed["archive"],"after")
    return sealed

def official(folder,pin):
    w=book(folder,pin)
    data=load(folder/"identity.json",pin)
    need(set(data)==set("archive command compiler inputs map size worker".split()),"package receipts only")
    by_name={Path(k).name:v for k,v in data["inputs"].items()}
    same(len(by_name),len(data["inputs"]),"ambiguous link inputs")
    need(set(by_name)==set(PINS)|{"paired.c","manifest.json","mechdeflate.h","libmechdeflate.a"},"link inputs")
    for name,h in dict(PINS,**{"paired.c":sha(read(HERE/"paired.c")),"libmechdeflate.a":w["archive"]}).items():
        same(by_name[name],h,"wrong link input "+name)
    return w


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("mech","bench","archive","plan","cli","output"):
        p.add_argument(k,type=Path)
    for key in "abr":
        p.add_argument("--"+key,required=True,type=Path)
        p.add_argument("--id-"+key,required=True)
    a=p.parse_args()
    workers={k.upper():official(getattr(a,k),getattr(a,"id_"+k)) for k in "abr"}
    data=freeze(a.mech,a.bench,workers,a.archive,a.plan,a.cli)
    with a.output.open("x") as f:f.write(canonical(data)+"\n")
    pin=sha(read(a.output))
    same(data,verify(a.output,pin),"write")
    print(pin)
