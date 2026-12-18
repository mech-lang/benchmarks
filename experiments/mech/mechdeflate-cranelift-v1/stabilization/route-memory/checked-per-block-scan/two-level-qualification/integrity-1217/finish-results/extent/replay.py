"""Bind source, workers, transfer tests and raw blocks, then rebuild the extent study tables."""
import argparse
import csv
import gzip
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
FROZEN = "358964e12fb154b75bcf5fa92ab273cdb0eeca4f"

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def check(condition,reason):
    if not condition: raise ValueError(reason)

def verify(pin):
    manifest=ROOT/"SHA256SUMS"
    check(digest(manifest)==pin,"wrong root pin")
    names=set()
    for line in manifest.read_text().splitlines():
        h,path=line.split("  ",1)
        p=ROOT/path
        check(p.resolve().is_relative_to(ROOT) and not p.is_symlink() and path not in names,path)
        check(digest(p)==h,path)
        names.add(path)
    present={str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and p!=manifest}
    check(names==present,"unexpected inventory")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pin")
    for k in ("integrity","brief","stage","dest"):
        parser.add_argument(k,type=Path)
    a=parser.parse_args()
    check(sys.version_info[:2]==(3,14) and __debug__,"use Python 3.14 with assertions")
    verify(a.pin)
    def git(*args):
        return subprocess.check_output(["git","-C",a.integrity,*args],text=True).strip()
    check(git("rev-parse","HEAD")==FROZEN and not git("status","--porcelain"),"use the clean frozen benchmark checkout")
    sys.path.insert(0,str(a.integrity.resolve()/"matched"))
    from protocol import load,same,sha,canonical
    from known import check_offline
    from report import report
    from build import PINS
    from runs.data import samples,CONTROL
    import summarize
    src=ROOT/"runs"
    a.dest.mkdir()
    def inputs():
        return samples(a.brief,a.stage)
    cases=[m for m,s,p in inputs()]
    same(len(cases),273,"expected panel")
    same(digest(src/"answers.json"),"82d1c0e8d7affbbb52f3d956fbdff57dd7e21c5a45b1b2b4cd48dd88c0f1bfca","exposed tests")
    pins={"A":CONTROL,"B":(src/"worker.pin").read_text().strip()}
    old="3c4e3a182680599a150c6db7d10c95d489354331973afee0976cef8c92bd38b0"
    new="d701608f58306fb0d1913d06d073b0dddeb25fc0331081f1d1b3ac2dcd4f4386"
    same((src/"source.pin").read_text().strip(),new,"source pin")
    omitted={r["path"]:r["sha256"] for r in csv.DictReader((ROOT/"artifacts.csv").open())}
    for path,h in [("base2/source.o",old),("extent1/source.o",new),("extent1/decoded.o",new)]:
        same(omitted["runs/"+path],h,"checked object")
    objects={}
    for tag,obj in [("A",old),("B",new)]:
        folder=ROOT/"components"/tag
        pin=pins[tag]
        record=load(folder/"identity.json",pin)
        with gzip.open(folder/"link.map.gz","rb") as f:
            same(hashlib.file_digest(f,"sha256").hexdigest(),record["map"],"link map")
        files=record["inputs"]
        for name,h in dict(PINS,**{"paired.c":digest(a.integrity/"matched/paired.c")}).items():
            same([v for p,v in files.items() if Path(p).name==name],[h],name)
        required=["26c3a4bd71243186d490042176f49f53435c34dc0d675d523a1da74bde3c0ae6",obj,
                  "a5d9dda258e612c25f928f8dd50b3fb2c963de08633d1fa91065630cb049e1ab",
                  "8b5f4b61a1599e92d7e38421ca08ed457f765d882c80da5cf07811903c623e4b"]
        check(all(h in files.values() for h in required),"object mismatch "+tag)
        same(sha(canonical(required).encode()),record["archive"],"component identity")
        same(record["worker"],omitted["components/"+tag+"/paired"],"worker")
        objects[tag]=dict(archive=record["archive"],identity=pin,digest=record["worker"],size=record["size"])
        import json
        observer=json.loads((src/"probes"/(tag+".json")).read_text())
        same(observer["original"],obj,"observer target")
        same(observer["observer"],digest(src/"observe.c"),"diagnostic source")
        same(observer["worker"],omitted["runs/probes/"+tag+"-diagnostic"],"untimed worker")
        check(observer["worker"]!=record["worker"],"observer in timed path")
        for pos in ("before","after"):
            check_offline(src/(pos+"-"+tag),objects[tag],inputs,("mech","c"),False)
    diagnostics=list(csv.DictReader((src/"probes/checks.csv").open()))
    for i,(d,m) in enumerate(zip(diagnostics,cases,strict=True)):
        same([int(d["id"]),d["name"],d["study"],int(d["size"]),d["input_sha256"],d["prefix_sha256"]],
             [i,m["case"],m["study"],m["input_bytes"],m["input_sha256"],m["prefix_sha256"]],"diagnostic inventory")
        same([int(d["body_length"]),d["body_sha256"]],list(m["mech"]),"diagnostic output")
    print("273 observer comparisons and 2184 before/after stream receipts verified",flush=True)
    for run,seed in [("first",20261221),("second",20261222)]:
        pin=(src/(run+".pin")).read_text().strip()
        folder=src/run
        plan=load(folder/"plan.json",pin)
        same(plan["workers"],objects,"worker identities")
        same([plan["seed"],plan["cold"],plan["dataset"]],[seed,False,"history-extent-"+run],"schedule")
        dest=a.dest/run
        rows=report(folder,pin,cases,dest)
        same(len(rows),546,"row count")
        for table in ("cases.csv","summary.csv"):
            same(digest(dest/table),digest(src/(run+"-report")/table),"changed table")
        print(run,len(rows),"verified",flush=True)
    summarize.run(src,a.dest/"review")
    for name in ("changes.csv","groups.csv","exceptions.csv","suppressed.csv"):
        same(digest(a.dest/"review"/name),digest(ROOT/"review"/name),"changed comparison")
    print("Development experiment only. The release verdict is unchanged.")
if __name__=="__main__":
    main()

