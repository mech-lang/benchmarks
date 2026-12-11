import json,sys,hashlib,subprocess,os
from pathlib import Path
release,ref,out=map(Path,sys.argv[1:])
inputs=json.loads((release/'level12-smoke/inputs.json').read_text())
pin=json.loads((ref/'level12-reference.json').read_text())['silesia_independent_inflation']
def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
actors={k:inputs['silesia_actors'][k] for k in ['archive','libdeflate']}
for k,a in actors.items():
    assert sha(a['path'])==a['sha256']
audit={'actors':actors,'archive':inputs['archive_binding']['archive'],'rows':{},'calls_per_actor_per_file':1}
assert sha(audit['archive']['path'])==audit['archive']['sha256']
order=['xml','x-ray','mr']+[n for n in pin if n not in ('xml','x-ray','mr')]
for i,name in enumerate(order):
    path=Path(inputs['corpus'])/name
    assert sha(path)==inputs['silesia_inputs'][name]['sha256']
    row={}
    for k in list(actors)[::(1 if i%2==0 else -1)]:
        env=os.environ.copy()
        if k=='archive': env['MECHDEFLATE_LEVEL']='12'
        ready,result=subprocess.check_output([actors[k]['path'],path],input=b'NQ',env=env).splitlines()
        assert ready==b'READY'
        ns,size=map(int,result.split())
        row[k]={'ns':ns,'bytes':size,'frozen_length_match':size==pin[name]['F' if k=='archive' else k]['bytes']}
    row['time_ratio']=row['archive']['ns']/row['libdeflate']['ns']
    audit['rows'][name]=row
    print(name, round(row['archive']['ns']/1e6,2),round(row['libdeflate']['ns']/1e6,2),round(row['time_ratio'],4),row['archive']['bytes'],row['libdeflate']['bytes'],flush=True)
    out.write_text(json.dumps(audit,indent=2)+'\n')
print('totals',*[sum(row[k]['ns'] for row in audit['rows'].values())/1e9 for k in actors],sum(row['time_ratio']<1 for row in audit['rows'].values()))
