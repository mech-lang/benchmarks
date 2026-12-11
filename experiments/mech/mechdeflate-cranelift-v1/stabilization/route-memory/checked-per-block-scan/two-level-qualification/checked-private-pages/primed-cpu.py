from pathlib import Path
from hashlib import sha256
import json,sys,subprocess,zlib
release,ref,driver,out=map(Path,sys.argv[1:5])
level=int(sys.argv[5])
suites=sys.argv[6:]
assert level in (6,12)
def read(p):
    return json.loads(p.read_bytes())
def checksum(b):
    return sha256(b).hexdigest()
def decode(raw):
    d=zlib.decompressobj(-15)
    result=d.decompress(raw)+d.flush()
    assert d.eof and not d.unused_data and not d.unconsumed_tail
    return result
fixtures=read(ref/'level12-fixture-stage/fixtures.json')
files=read(ref/'silesia/corpus.json')['files']
six=read(release/'level6-full/verified.json')
twelve=read(ref/'level12-reference.json')['silesia_independent_inflation']
results={'schedule':'diagnostic, one correctness call and one measured call per actor per case','level':level,'driver_sha256':checksum(driver.read_bytes()),'suites':{}}
with subprocess.Popen([driver,str(level)],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
    for suite in suites:
        assert suite in ('fixtures','silesia')
        rows={}
        cases=fixtures if suite=='fixtures' else [dict(name=n,input=ref/'silesia'/n,prefix=release/'level6-full/empty-prefix',capacity=0,input_sha256=h['sha256']) for n,h in files.items()]
        for i,c in enumerate(cases):
            name=c['name']
            x=Path(c['input']).read_bytes()
            p=Path(c['prefix']).read_bytes()
            assert checksum(x)==c['input_sha256']
            for observation in range(2):
                proc.stdin.write(f"{c['input']} {c['prefix']} {c['capacity']} {i%2}\n".encode())
                proc.stdin.flush()
                mt,lt,ml,ll,mc,lc=map(int,proc.stdout.readline().split())
                m=proc.stdout.read(ml);l=proc.stdout.read(ll)
                assert len(m)==ml and len(l)==ll and m.startswith(p) and l.startswith(p)
                raw=m[len(p):],l[len(p):]
                assert all(decode(r)==x for r in raw)
                if observation==0:
                    check=(checksum(m),checksum(l))
                    first_call=dict(mech_ns=mt,libdeflate_ns=lt,mech_thread_cpu_ns=mc,libdeflate_thread_cpu_ns=lc)
                    continue
                assert check==(checksum(m),checksum(l))
            row={'name':name,'precheck':first_call,'first':'mech' if i%2==0 else 'libdeflate','time_ratio':mt/lt,'identical':m==l,'inflated':True}
            for k,t,a in zip(['mech','libdeflate'],[mt,lt],raw,strict=True):
                h=dict(bytes=len(a),sha256=checksum(a))
                if level==6:
                    assert h==six[suite][name][k],(name,k,h,six[suite][name][k])
                elif suite=='silesia':
                    assert h==twelve[name]['F' if k=='mech' else k]
                elif k=='mech':
                    assert checksum(m)==c['expected_sha256'] and m==Path(c['expected']).read_bytes(),name
                row[k]=dict(ns=t,thread_cpu_ns=mc if k=='mech' else lc,**h)
            rows[name]=row
        totals={k:{a:sum(row[k][a] for row in rows.values()) for a in ['ns','thread_cpu_ns','bytes']} for k in ['mech','libdeflate']}
        summary={'totals':totals,'wins':sum(v['time_ratio']<1 for v in rows.values()),'ties':sum(v['time_ratio']==1 for v in rows.values()),'thread_cpu_ratio':totals['mech']['thread_cpu_ns']/totals['libdeflate']['thread_cpu_ns'],'ratio':totals['mech']['ns']/totals['libdeflate']['ns'],'identical':sum(v['identical'] for v in rows.values())}
        results['suites'][suite]=dict(summary=summary,rows=rows)
        print(level,suite,summary,flush=True)
        out.write_text(json.dumps(results,indent=2)+'\n')
    proc.stdin.close()
    assert proc.wait()==0
