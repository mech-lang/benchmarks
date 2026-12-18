"""Pin all four decisions independently and make the review tables easy to find."""
import csv,hashlib,json,os,shutil,subprocess
from pathlib import Path
root=Path.cwd()
work=Path(os.environ["WORK"])
q=root/"evidence/qualification"
logs=root/"receipts-03"
v=json.loads((work/'first-verdict.json').read_bytes())
def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(name,value):
    (q/name).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def need(test,label):
    if not test:raise ValueError(label)
pub={}
for op in ['public-collect','public-verify']:
    out=(logs/op/'stdout').read_text().splitlines()
    s,=[json.loads(line) for line in out if line.startswith('{"12"')]
    if pub:need(pub==s,'public replay disagreement')
    pub=s
need(pub["archive"]==v['package']['archive'] and pub['measurements']==os.environ["PUBLIC_EVIDENCE_SHA"] and
     pub['plan']==os.environ["PUBLIC_SHA"],"public identity")
dump("public.json",{k:pub[k] for k in ['6','12']})
copies=[
 ("first-verdict.json","verdict.json"),("freeze.json","freeze.json"),("extra/lines.csv","lines.csv"),
 ("formal-account/level6-bounds.csv","level6-bounds.csv"),("formal-account/level12-paired.csv","level12-paired.csv"),
 ("formal-account/level12-legs.csv","level12-legs.csv"),("formal-account/level12-previous.csv","level12-previous.csv"),
 ("formal-account/historical-crosswalk.csv","historical-crosswalk.csv"),("known-account/groups.csv","groups.csv"),
 ("known-account/ledger.csv","ledger.csv"),("known-account/exceptions.csv","exceptions.csv"),
 ("known-report/contrast.csv","contrast.csv"),("details/cold.csv","cold.csv"),("details/panel-contrasts.csv","panel-contrasts.csv"),
 ("details/level6-spread.csv","level6-spread.csv"),("details/all-actor-leg-misses.csv","all-actor-leg-misses.csv")]
for file,to in copies:shutil.copyfile(work/file,q/to)
dump('tables.json',dict(copies))
receipts={p.name:int((p/'exit').read_text()) for p in logs.iterdir() if p.is_dir()}
need({k:v for k,v in receipts.items() if v}=={'verify':2,'verify-replay':2,'tamper':1},"phase results")
need((logs/'tamper/stdout').read_text().count(' 1 rejected ')==41,"tamper cases")
dump("pins.json",dict(freeze=os.environ['FREEZE_SHA'],archive=v['package']['archive'],tarball=v['package']['tarball'],cli=v['cli'],
     known=os.environ["KNOWN_SHA"],public=os.environ["PUBLIC_SHA"],public_evidence=pub["measurements"],verdict=sha(q/'verdict.json'),
     mech=os.environ['MECH_COMMIT'],bench=os.environ['BENCH_COMMIT'],verifier_exit=receipts["verify"],phase_exits=receipts,
     trees={k:subprocess.check_output(['git','-C',os.environ[k],'rev-parse','HEAD^{tree}'],text=True).strip() for k in ('M','B')},
     brief={s:sha(Path(os.environ['BRIEF'])/s) for s in ('comparisons.csv','history/extended.csv','history/matched-fixtures.csv','draws.json','inputs.py')}))
