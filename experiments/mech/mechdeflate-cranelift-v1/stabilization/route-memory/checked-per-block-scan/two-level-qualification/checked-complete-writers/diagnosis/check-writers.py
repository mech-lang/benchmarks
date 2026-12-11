"""Locate the certified window fills in each compiler report and trace the selected phases."""
from pathlib import Path
import json,sys,re,hashlib,gzip
old,new,out=map(Path,sys.argv[1:])
def read(p):
    return gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes()
def fields(d):
    report=json.loads(read(d/'report.json.gz' if (d/'report.json.gz').exists() else d/'report.json'))
    log=read(d/'source.log.gz' if (d/'source.log.gz').exists() else d.with_suffix('.log')).decode()
    table=report['checked_admission_inventory']['nested_byte_tables']
    history,=[v['Ok'] for v in table['writer_action_coverage']['sliding_history'].values()]
    sites=[]
    for key in history['fills']:
        f=table['writer_resources']['history_fills'][str(key)]
        outer,child=f['scopes']
        assert outer['source']==key and child['parent']==key
        a,b=[r['header'] for r in (outer,child)]
        hits=[(h,int(m[1])) for h in (a,b) if (m:=re.search(rf'^mech_compact_numeric_{h}_vector grouped sliding products: (\d+)$',log,re.M))]
        assert len(hits)==1 and hits[0][1]==2
        sites.append(dict(parent=a,child=b,width=f['width'],selected=hits[0][0],groups=hits[0][1]))
    selected=report['object_attempts'][-1]
    assert selected['status']=='emitted'
    res=selected['checked_resources']
    return report['checked_admission_inventory'],dict(sites=sites,code=report['object_sizes']['function_body_bytes'],calls=res['production_outline_calls'],sha256=hashlib.sha256(read(d/'report.json.gz' if (d/'report.json.gz').exists() else d/'report.json')).hexdigest())
before,x=fields(old)
after,y=fields(new)
assert before==after
assert len(y['sites'])==len(x['sites'])==3
for a,b in zip(x['sites'],y['sites']):
    assert a['parent']==a['selected'] and b['child']==b['selected']
    assert {**a,'selected':b['child']}==b
out.write_text(json.dumps(dict(before=x,after=y,same_checked_inventory=True),indent=2)+'\n')
print(x['code'],y['code'],y['sites'])
