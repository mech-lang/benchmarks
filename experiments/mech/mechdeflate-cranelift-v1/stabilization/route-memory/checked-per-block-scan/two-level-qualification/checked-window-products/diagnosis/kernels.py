"""Verify historical producer code against the worker, without linking it to the library."""
from pathlib import Path
from hashlib import sha256
import json,runpy,sys,subprocess,struct,tarfile
history,final6,worker,support,out=map(Path,sys.argv[1:])
def sha(b):return sha256(b).hexdigest()
def run(path):return runpy.run_path(str(path.resolve()))
def text_section(b):
    assert struct.unpack_from('<I',b)[0]==0xfeedfacf
    off=32
    for _ in range(struct.unpack_from('<I',b,16)[0]):
        cmd,size=struct.unpack_from('<II',b,off)
        if cmd==0x19:
            for i in range(struct.unpack_from('<I',b,off+64)[0]):
                at=off+72+80*i
                if b[at:at+16].rstrip(b'\0')==b'__text' and b[at+16:at+32].rstrip(b'\0')==b'__TEXT':
                    base,n,offset=struct.unpack_from('<QQI',b,at+32)
                    return base,b[offset:offset+n]
        off+=size
    raise ValueError('Missing text section')
def sym(path):
    symbols={}
    for line in subprocess.check_output(['nm','-n',path]).decode().splitlines():
        if len(line.split())==3:
            address,kind,name=line.split()
            if kind in ('T','t'):symbols[name]=int(address,16)
    return symbols
pins=json.loads((final6/'pins.json').read_bytes())
exe=worker.read_bytes()
assert sha(exe)==pins['file_sha256']['actors/mech/worker']
base,text=text_section(exe)
symbols=sym(worker)
p=history/'probe-envelopes'
common=run(p/'guarded-history-fill/fuse-fill.py')
extend=run(p/'position-search/position-search.py')['extension']
scan=run(p/'probe-envelopes/emit-selective.py')['SelectiveScan']
regenerated=scan(common,extend,True).generate().encode()
assert regenerated==(p/'native/selective-producer/input.clif').read_bytes()
emitter=history/'parser-spill-attribution/replay/target/debug/mech-checked-region-replay'
out.mkdir()
result={'worker_sha256':sha(exe),'input_archives_sha256':{name:sha((history/(name+'.tar.gz')).read_bytes()) for name in ['parser-spill-attribution','probe-envelopes','search-refill-followups','search-limit-cache']},'support_sha256':sha(support.read_bytes()),'emitter_sha256':sha(emitter.read_bytes()),'method':'Static byte comparison only. No machine code from any prior artifact was added to the checked package.','kernels':{}}
with tarfile.open(support) as archive:
    for name,symbol,member in [('selective-producer','_probe_producer','probe-envelopes/selective-producer-native'),('rebase','_probe_rebase','probe-envelopes/rebase-native'),('refill','_probe_refill','search-limit-cache/fast-lazy-score/refill-native')]:
        code=archive.extractfile('silesia-throughput/'+member+'/region.bin').read()
        assert not archive.extractfile('silesia-throughput/'+member+'/region.relocs').read()
        offset=symbols[symbol]-base
        assert offset>=0 and text[offset:offset+len(code)]==code
        facts={'worker_symbol':symbol,'text_offset':offset,'bytes':len(code),'sha256':sha(code),'matches_worker':True}
        if name=='refill':
            assert code==(p/'refill/region.bin').read_bytes()
            with tarfile.open(history/'search-limit-cache.tar.gz') as bundle:
                source=bundle.extractfile('refill-vector.s').read()
                pins=json.loads(bundle.extractfile('build-pins.json').read())
                assert sha(source)=='a5dad3165ed4ac111f3f5467cfa21734d22e1536229d6805ecd663e415edaa3b'
                assert sha(source) in json.dumps(pins)
                assert code==bundle.extractfile('refill-vector.bin').read()
            asm=out/'refill-vector.s'
            asm.write_bytes(source)
            obj=out/'refill-vector.o'
            subprocess.run(['/usr/bin/as','-arch','arm64','-o',obj,asm],check=True)
            start,rebuilt=text_section(obj.read_bytes())
            assert rebuilt==code and start==0
            relocations=subprocess.check_output(['otool','-r',obj]).decode().splitlines()
            assert len(relocations)<=1,relocations
            facts.update(source_recompiled=True,assembly_sha256=sha(source),rebuilt_machine_code_sha256=sha(rebuilt))
            facts['note']='The original standalone arm64 assembly was assembled only to verify the archival input. The checked release generates its own code.'
        else:
            source=p/'native'/name/'input.clif'
            output=out/name
            subprocess.run([emitter,source,output,'lower-inspect'],check=True)
            assert code==(output/'region.bin').read_bytes()==(p/'native'/name/'region.bin').read_bytes()
            assert not (output/'region.relocs').read_bytes()
            facts.update(source_recompiled=True,clif_sha256=sha(source.read_bytes()),rebuilt_machine_code_sha256=sha((output/'region.bin').read_bytes()))
            if name=='selective-producer':
                facts['regenerated_from_archived_generator']=True
        result['kernels'][name]=facts
with tarfile.open(history/'search-refill-followups.tar.gz') as bundle:
    base=out/'refill-source'
    base.mkdir()
    for name in ['kernel/vector-refill.py','kernel/walking-helper.clif','kernel/fuse-fill.py','refill-vector-hashes/kernel.clif','refill-vector-hashes/kernel-check.json']:
        bundle.extract(name,base,filter='data')
    target=base/'refill-vector-hashes/kernel.clif'
    gen=run(base/'kernel/vector-refill.py')['rewrite']
    regenerated=gen((base/'kernel/walking-helper.clif').read_text(),run(base/'kernel/fuse-fill.py'),False)
    assert regenerated==target.read_text()
    subprocess.run([emitter,target,base/'recompiled','lower-inspect'],check=True)
    actual=(base/'recompiled/region.bin').read_bytes()
    assert sha(actual)==json.loads((target.parent/'kernel-check.json').read_bytes())['kernel_sha256']
    result['prior_vector_hashes']={'clif_sha256':sha(target.read_bytes()),'bytes':len(actual),'rebuilt_machine_code_sha256':sha(actual),'matches_prior_refill':True,'matches_final_refill':sha(actual)==result['kernels']['refill']['sha256']}
(out/'kernel-identities.json').write_text(json.dumps(result,indent=2)+'\n')
print([(k,v['bytes'],v['source_recompiled']) for k,v in result['kernels'].items()])
print(result['prior_vector_hashes'])
