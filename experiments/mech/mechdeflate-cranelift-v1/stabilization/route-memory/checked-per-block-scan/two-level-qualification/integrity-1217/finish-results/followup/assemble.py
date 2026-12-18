"""Create a copy of the separate post-freeze experiments, excluding executable files."""
from pathlib import Path
import csv
import gzip
import hashlib
import json
import os
import shutil
from importlib.util import module_from_spec,spec_from_file_location

cwd=Path.cwd()
here=cwd/"evidence"/"followup"
runs=here/"runs"
components=here/"components"
def digest(f):
    with f.open("rb") as b: return hashlib.file_digest(b,"sha256").hexdigest()
def check(x,detail):
    if not x: raise ValueError(detail)
def cp(f,new):
    check(f.is_file() and not f.is_symlink() and not new.exists(),f)
    new.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(f,new)
    check(digest(f)==digest(new),f)
for f in sorted((cwd/"followup").rglob("*")):
    if not f.is_file() or "__pycache__" in f.parts:continue
    if f.name=="unit":
        check(digest(f)==f.with_name("unit.sha256").read_text().strip(),f)
        continue
    check(f.stat().st_size<2**22,f)
    cp(f,runs/f.relative_to(cwd/"followup"))
cp(cwd/"audit/load-followup03.log",here/"preflight.log")
cp(cwd/"changes/history/make.py",here/"commands/changes/history/make.py")
cp(cwd/"evidence/controls/history.csv",here/"prior-activity.csv")
for label in ("base","stripe","demand","trace"):
    src=cwd/"trials"/("after-"+label)
    link=src.with_name(src.name+"-link")
    z=components/label
    for line in (src/"receipt").read_text().splitlines():
        h,name=line.split("  ",1)
        check(digest(src/"host"/name)==h,name)
    for f in ("receipt","build.jsonl","build.log","runtime.patch","host/Cargo.toml","host/Cargo.lock","gpu/Cargo.toml"):
        cp(src/f,z/f)
    for f in sorted(link.iterdir()):
        if f.name in ("paired","consumer","limit","link.map"):continue
        cp(f,z/f.name)
    identity=json.loads((link/"identity.json").read_bytes())
    check(digest(link/"paired")==identity["worker"],label)
    check(digest(link/"link.map")==identity["map"],label)
    if label!="trace":
        guards=json.loads((link/"guards.json").read_bytes())
        check([digest(link/i) for i in ("consumer","limit")]==guards["binary"],label)
    with (link/"link.map").open("rb") as f,(z/"link.map.gz").open("xb") as g,gzip.GzipFile(filename="",mode="wb",fileobj=g,mtime=0,compresslevel=3) as w:
        shutil.copyfileobj(f,w)
check((runs/"demand/test2/tests.exit").read_text().strip()=="0","tests")
for base in (runs,runs/"demand"):
    check((base/"before.stdout").read_bytes()==(base/"after.stdout").read_bytes(),"stream seals")
    check(not (base/"collect.stderr").read_bytes(),"worker output")
print("staged development records")

