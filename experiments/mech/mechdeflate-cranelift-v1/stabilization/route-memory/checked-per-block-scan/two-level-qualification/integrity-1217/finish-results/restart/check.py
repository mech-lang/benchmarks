"""Check a refusal and its subsequent rehearsal independently of a later campaign."""
from pathlib import Path
import hashlib
import json
import sys
import tarfile


def need(test, label):
    if not test:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def index(data):
    lines = data.decode().splitlines()
    table = dict(line.split("  ",1)[::-1] for line in lines)
    need(len(table)==len(lines)>0, "duplicate or empty index")
    return table


def check(pin):
    sums = Path("SHA256SUMS").read_bytes()
    need(sha(sums)==pin, "outer pin")
    for p,h in index(sums).items():
        need(sha(Path(p).read_bytes())==h,p)
    files = index(Path("records.sha256").read_bytes())
    seen = set()
    with tarfile.open("records.tar.gz") as tar:
        values = {}
        for f in tar:
            need(f.isfile() and f.name in files and f.name not in seen, f.name)
            data = tar.extractfile(f).read()
            need(sha(data)==files[f.name],f.name)
            values[f.name]=data
            seen.add(f.name)
    need(seen == set(files), "incomplete packet")
    for where, rc in [("01/prepare",2),("02/prepare",0),("02/build",0),("02/compiler-checks",1)]:
        name = "receipts-"+where+"/"
        for p,h in index(values[name+"control.sha256"]).items():
            need(sha(values[name+p])==h,p)
        need(int(values[name+"exit"])==rc,where)
    base="qualification-02/results/"
    receipt = json.loads(values[base+"build.receipt.json"])
    need(receipt["identity"]==sha(values[base+"identity.json"]),"identity")
    cli=receipt["result"]["cli"]
    need(len(cli["libraries"])==354 and sha(values[base+"standard-artifacts.jsonl"])==cli["catalog"],"catalog")
    first = values[base+"regressions/focused.log"]
    need(b"25 passed; 1 failed" in first and b"Number(2126)" in first and b"right: 2121" in first,"refusal")
    need(int(values["repairs/scan/r1/status"])!=0,"first diagnostic failure")
    base = "repairs/scan/r2/"
    result = json.loads(values[base+"test-rehearsal.json"])
    names = [x for items in result["tests"].values() for x in items]
    need(len(names)==len(set(names))==result["unique"]==231,"distinct tests")
    need(int(values[base+"diagnostic.exit"])==0 and int(values[base+"status"])==0,"rehearsal")
    probes=values[base+"confirmation.log"].decode()
    for x in (cli["sha256"],cli["catalog"],"absent-guard rejected before emission","disconnected-defer rejected before emission"):
        need(x in probes,x)
    report=json.loads(Path("scan-evidence.json").read_bytes())
    for key in ("cursors","resources"):
        need(len({t[key] for t in report["digests"].values()})==1,key)
    print("Verified",len(seen),"files, both stopped attempts and the separate 231-test rehearsal")


if __name__=="__main__":
    check(sys.argv[1])
