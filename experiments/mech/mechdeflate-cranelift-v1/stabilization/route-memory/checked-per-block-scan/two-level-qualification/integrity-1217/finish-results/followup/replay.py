"""Rebuild the two post-freeze comparisons plus the identical-build control from raw blocks."""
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
    from protocol import load,development,same,sha,canonical
    from known import check_offline
    from report import report
    from build import PINS
    import analyze
    src=ROOT/"runs"
    a.dest.mkdir()
    def samples():
        for m,s,p in development(a.brief,a.stage):
            if m["level"]==6 and m["panel"]=="main" and m["study"]!="silesia":
                yield m,s,p
    cases=[m for m,s,p in samples()]
    same(len(cases),249,"expected panel")
    def identify(label):
        folder=ROOT/"components"/label
        pin=digest(folder/"identity.json")
        record=load(folder/"identity.json",pin)
        with gzip.open(folder/"link.map.gz","rb") as f:
            same(hashlib.file_digest(f,"sha256").hexdigest(),record["map"],"map")
        files=record["inputs"]
        for name,h in dict(PINS,**{"paired.c":digest(a.integrity/"matched/paired.c")}).items():
            same([v for p,v in files.items() if Path(p).name==name],[h],name)
        required=["26c3a4bd71243186d490042176f49f53435c34dc0d675d523a1da74bde3c0ae6",
                  "3c4e3a182680599a150c6db7d10c95d489354331973afee0976cef8c92bd38b0",
                  "a5d9dda258e612c25f928f8dd50b3fb2c963de08633d1fa91065630cb049e1ab",
                  (folder/"receipt").read_text().split()[0]]
        check(all(h in files.values() for h in required),"object mismatch "+label)
        same(sha(canonical(required).encode()),record["archive"],"component identity")
        same(digest(folder/"runtime.patch"),(folder/"receipt").read_text().splitlines()[4].split()[0],"patch receipt")
        same(digest(folder/"build.jsonl"),(folder/"receipt").read_text().splitlines()[5].split()[0],"cargo receipt")
        return dict(archive=record["archive"],identity=pin,digest=record["worker"],size=record["size"])
    objects={arm:identify(arm) for arm in ("base","stripe","demand","trace")}
    events=list(csv.DictReader((src/"diagnosis/first-access.csv").open()))
    same(len(events),261,"instrumented calls")
    same(sum(bool(r['first']) for r in events),56,"deferred starts")
    check(all(r['first'] in ('','0') for r in events),"initial page")
    for arms,base in (("stripe",src),("demand",src/"demand")):
        same(digest(base/"runtime.patch"),digest(ROOT/"components"/arms/"runtime.patch"),"tested patch")
        for tag,key in (("base","base"),("stripe",arms)):
            for pos in ("before","after"):
                check_offline(base/(pos+"-"+tag),objects[key],samples,("mech","c"),False)
        for run,seed in [("first",20261218),("second",20261220),("control",20261219)]:
            if run=="control" and arms=="demand":continue
            folder=base/run
            h=(base/(run+".pin")).read_text().strip()
            plan=load(folder/"plan.json",h)
            role="base" if run=="control" else arms
            same(plan["workers"],{"A":objects["base"],"B":objects[role]},"identity")
            same([plan["seed"],plan["cold"],plan["dataset"]],[seed,False,
                ("history-stripes-" if arms=="stripe" else "history-demand-")+run],"schedule")
            dest=a.dest/(arms+"-"+run)
            rows=report(folder,h,cases,dest)
            for table in ["cases.csv","summary.csv"]:
                same(digest(dest/table),digest(base/(run+"-report")/table),"changed table")
            print(arms,run,len(rows),"verified",flush=True)
    analyze.run(ROOT,a.dest/"review")
    for table in ("changes.csv","groups.csv","exceptions.csv"):
        same(digest(a.dest/"review"/table),digest(ROOT/"review"/table),"changed comparison")
    print("Development only. Release status unchanged.")
if __name__=="__main__":
    main()

