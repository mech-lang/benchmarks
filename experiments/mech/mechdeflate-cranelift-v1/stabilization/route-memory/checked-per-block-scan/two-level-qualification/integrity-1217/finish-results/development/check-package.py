"""Unpack verified development evidence to a new directory and rerun all pilot reports."""
import argparse,csv,hashlib,os,subprocess,sys,tarfile
from pathlib import Path
root=Path(__file__).resolve().parent
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(value,label):
    if not value:raise ValueError(label)
def main(a):
    require(digest(root/'SHA256SUMS')==a.expected,"wrong outer inventory")
    for row in (root/'SHA256SUMS').read_text().splitlines():
        pin,name=row.split(None,1)
        require(Path(name).name==name and digest(root/name)==pin,name)
    with (root/'files.csv').open(newline='') as f: rows=list(csv.DictReader(f))
    require(len({r['file'] for r in rows})==len(rows)>0,"empty or duplicate raw inventory")
    a.out.mkdir()
    with tarfile.open(root/'development.tar.gz','r|gz') as archive:
        for target,rec in zip(archive,rows,strict=True):
            require(target.isreg() and target.name==rec['file'] and target.size==int(rec['bytes']),target.name)
            archive.extract(target,a.out,filter='data')
            require(digest(a.out/target.name)==rec['sha256'],target.name)
    for other,rel in [('panels.csv','pilots/all-ab.csv'),('preliminary.csv','gate2/short/crossed.csv'),
                      ('history.csv','diagnostics/stats-1/activity.csv'),('blocks.csv','diagnostics/more1/blocks.csv'),
                      ('divergent.csv','diagnostics/differential1/mismatches.csv'),('public-rehearsal.json','dev/public-validation-2.log')]:
        require(digest(root/other)==digest(a.out/rel),other)
    subprocess.run([sys.executable,'-B',a.out/'audit/replay-experiments.py',a.brief,a.level6],check=True)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("expected")
    for k in ('brief','level6','out'):p.add_argument(k,type=Path)
    main(p.parse_args())
