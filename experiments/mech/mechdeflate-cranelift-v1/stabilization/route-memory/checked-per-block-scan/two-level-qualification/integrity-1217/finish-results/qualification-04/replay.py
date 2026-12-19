"""Extract the authenticated raw records and independently recount the release outcomes.
Full replay needs Python 3.14, the frozen benchmark code, the reviewed brief and a
regenerated Level 6 stage. The optional host check reruns the release verifier on
the original development Mac and rewrites its verdict as specified by that verifier.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parent


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def unpack(pin, dst, include_maps):
    checksum = ROOT/"SHA256SUMS"
    need(digest(checksum)==pin, "packet pin")
    for line in checksum.read_text().splitlines():
        h, name = line.split("  ", 1)
        need(Path(name).name==name and not (ROOT/name).is_symlink(), name)
        need(digest(ROOT/name)==h, name)
    dst.mkdir()
    with (ROOT/"files.csv").open(newline="") as f:
        manifest = list(csv.DictReader(f))
    pos = 0
    archives = sorted(ROOT.glob("raw-*.tar.gz"))
    need(archives and manifest, "empty evidence")
    for bundle in archives:
        with tarfile.open(bundle, mode="r|gz") as arc:
            for entry in arc:
                rel = Path(entry.name)
                need(entry.isfile() and not entry.islnk() and not rel.is_absolute()
                     and ".." not in rel.parts and str(rel)==entry.name, entry.name)
                row = manifest[pos]
                need(row["file"]==entry.name and int(row["bytes"])==entry.size, entry.name)
                target = dst/rel
                target.parent.mkdir(exist_ok=True, parents=True)
                # Link maps can be very large. Verify them in memory on a
                # small volume, while retaining every byte in the archive.
                if not include_maps and (rel.suffix==".map" or rel.name.endswith("link-map.txt")):
                    with arc.extractfile(entry) as src:
                        need(hashlib.file_digest(src,"sha256").hexdigest()==row["sha256"],entry.name)
                    pos += 1
                    continue
                with arc.extractfile(entry) as f, target.open("xb") as out:
                    while b:=f.read(262144):
                        out.write(b)
                need(digest(target)==row["sha256"], entry.name)
                pos += 1
    need(pos==len(manifest), "missing files")
    print(pos, "raw files verified", flush=True)


def compare(old,new):
    items = {x.name:digest(x) for x in old.glob("*.csv")}
    need(items and items=={x.name:digest(x) for x in new.glob("*.csv")}, old)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pin",help="out-of-band SHA-256 of SHA256SUMS")
    for k in ("integrity","brief","stage","dest"):
        p.add_argument(k, type=Path)
    p.add_argument("--host", type=Path,help="original absolute qualification directory")
    p.add_argument("--maps",action="store_true",help="extract verified linker maps as well")
    a = p.parse_args()
    need(sys.version_info[:2]==(3,14) and __debug__, "use Python 3.14 with asserts")
    dst = a.dest.resolve()
    unpack(a.pin,dst,a.maps)
    ref = json.loads((ROOT/"pins.json").read_bytes())
    for name,link in json.loads((ROOT/"tables.json").read_bytes()).items():
        need(digest(dst/name)==digest(ROOT/link),name)
    for name,h in ref["brief"].items():need(digest(a.brief/name)==h,name)
    f = dst/"freeze.json"
    need(digest(f)==ref["freeze"], "freeze")
    seal = json.loads(f.read_bytes())
    need(subprocess.check_output(["git","-C",a.integrity,"rev-parse","HEAD"],text=True).strip()
         ==seal["bench"], "use the frozen benchmark checkout")
    need(not subprocess.check_output(["git","-C",a.integrity,"status","--porcelain"]), "dirty checkout")
    need(digest(a.integrity/'finish/PLAN.md')==seal['command_plan'], "protocol")
    need(digest(dst/'known/matched/plan.json')==ref['known'], "matched plan")
    need(seal['bench']==ref['bench'] and seal['cli']==ref['cli'], "tool identity")
    need(seal["archive"]==ref["archive"] and seal["mech"]==ref["mech"],"candidate")
    for name in ("before","after"):
        need((dst/"known"/name).is_dir(),name)
    controls = dst/"results"
    need(digest(controls/"verdict.json")==digest(dst/"first-verdict.json")==ref["verdict"],"verdict mismatch")
    verdict = json.loads((controls/"verdict.json").read_bytes())
    import runpy
    phases=runpy.run_path(str(ROOT/'phase-results04.py'))['phase_results'](dst/'receipts-04',verdict)
    need(phases==ref['phase_exits'] and phases['verify']==ref['verifier_exit'],"stage decision")
    need(verdict["cli"]==seal["cli"], "different compiler")
    for k,h in verdict["receipts"].items():
        need(digest(controls/(k+".receipt.json"))==h,k)
    for phase in ("smoke","performance"):
        receipt = json.loads((controls/(phase+".receipt.json")).read_bytes())
        suffix="smoke" if phase=="smoke" else "full"
        for k in ("6","12"):
            group = controls/("level"+k+"-"+suffix)
            inventory = {str(x.relative_to(group)):digest(x) for x in group.rglob("*") if x.is_file()}
            if k=="12":
                # These are links to public drivers. Keep binaries on the recorded host.
                bindings = json.loads((controls/"functional.receipt.json").read_bytes())["files"]["binding"]
                need(bindings["level12-binding.json"]==digest(controls/"public-drivers/level12-binding.json"),"worker binding")
                inventory["archive-fixture/mech-worker"]=bindings["fixture-worker"]
                inventory["archive-fixture/metadata.json"]=bindings["level12-binding.json"]
            need(inventory==receipt["files"][k], "unsealed "+str(group))
    def run(*args):
        subprocess.run([sys.executable,"-B",*args],check=True)
    run(ROOT/"qualification-ledger.py",controls,a.brief,dst/"formal")
    run(a.integrity/"matched/known.py","replay",f,ref["freeze"],a.brief,a.stage,
        dst/"known","--pin",ref["known"],"--out",dst/"reports")
    run(a.integrity/"finish/account.py",a.brief,dst/"reports",dst/"account")
    run(ROOT/"qualification-ledger.py","history",a.brief,dst/"account/ledger.csv",dst/"formal")
    run(ROOT/"reconcile04.py",dst/"previous/ledger.csv",dst/"account/ledger.csv",dst/"comparison.csv")
    need(digest(dst/"comparison.csv")==digest(ROOT/"changes-from-03.csv"),"previous campaign comparison")
    compare(dst/"known-report",dst/"reports")
    compare(dst/"known-account",dst/"account")
    compare(dst/"formal-account",dst/"formal")
    run(ROOT/"qual-details.py",dst,dst/"diagnostics")
    compare(dst/"details",dst/"diagnostics")
    sys.path[:0] = [str(a.integrity/x) for x in ("public","records")]
    from original import PIN, scores, table
    pub = dst/"public"
    need(digest(pub/"evidence.json")==ref["public_evidence"] and digest(pub/"plan.json")==ref["public"], "public pins")
    output = scores(pub,table(a.integrity/"records/published.csv",PIN),False)
    need(json.loads(json.dumps(output))==json.loads((ROOT/"public.json").read_bytes()),"public results")
    for level, row in output.items():
        print("Original protocol",level,row)
    if a.host:
        host = a.host.resolve()
        need(digest(host/"relocated/lib/libmechdeflate.a")==seal["archive"], "host archive")
        need(digest(host/"results/verdict.json")==ref["verdict"],"host verdict")
        env = {k:v for k,v in os.environ.items() if k not in ("CARGO_TARGET_DIR","RUSTC_WRAPPER","RUSTFLAGS","PYTHONPATH","PYTHONOPTIMIZE")}
        rc = subprocess.run([sys.executable,"-B",a.integrity.parent/"release-closeout/verify-release.py",host/"results"],env=env).returncode
        need(rc==ref["verifier_exit"] and digest(host/"results/verdict.json")==ref["verdict"],"host replay")
    print("Reproduced recorded decision", verdict["overall"], "verifier exit", ref["verifier_exit"])
    print("Reviewer confirmation is separate.")


if __name__=="__main__":
    main()
