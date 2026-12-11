import hashlib,sys,runpy,json,subprocess,struct
from pathlib import Path
trial,recipe=map(Path,sys.argv[1:])
stage=trial/'package-run'
pkg=stage/'relocated/mechdeflate'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
check=runpy.run_path(str(recipe/'verify-production-packages.py'))
pins={**check['FROZEN_INPUTS'],6:runpy.run_path(str(recipe/'level6-final-source/verify-inputs.py'))['LEVEL6']}
archive=(stage/'archive.sha256').read_text().split()[0]
d=check['verify_package'](pkg,sha(trial/'mech'),'mechdeflate',(6,12),pins,archive)
def load(p):return json.loads(p.read_bytes())
for level in (6,12):
    folder=trial/f'level{level}'
    compiled=pkg/('levels/6' if level==6 else 'build')/'program.o'
    report=load((pkg/'levels/6' if level==6 else pkg)/'checked-compiler-report.json')
    direct=load(folder/'report.json')
    for key in ('checked_admission_inventory','source_revision'):
        assert report[key]==direct[key],key
    assert report['object_attempts'][-1]['checked_resources']==direct['object_attempts'][-1]['checked_resources']
    def sections(p):
        data=p.read_bytes()
        assert struct.unpack_from('<I',data)[0]==0xfeedfacf
        ncommands=struct.unpack_from('<I',data,16)[0]
        command=32;out={}
        for _ in range(ncommands):
            id,size=struct.unpack_from('<II',data,command)
            if id==0x19:
                for i in range(struct.unpack_from('<I',data,command+64)[0]):
                    offset=command+72+80*i
                    title='/'.join(data[o:o+16].split(b'\0')[0].decode() for o in (offset+16,offset))
                    n,at,align,rel,nrel=struct.unpack_from('<QIIII',data,offset+40)
                    assert title not in out
                    out[title]=[n,align,hashlib.sha256(data[at:at+n]).hexdigest(),hashlib.sha256(data[rel:rel+nrel*8]).hexdigest()]
            command+=size
        assert '__TEXT/__text' in out
        return out
    assert sections(compiled)==sections(folder/'diagnostic.o')
    if level==12:assert sha(compiled)==sha(folder/'diagnostic.o')
    counts=subprocess.check_output(['otool','-tvV',compiled]).count(b'uqsub.8h')
    assert counts>=8
    d['levels'][level].update(grouped_unsigned_halfword_subtractions=counts,diagnostic_sections_match=True,diagnostic_resources_match=True,diagnostic_object_sha256=sha(folder/'diagnostic.o'),object_sha256=sha(compiled))
    print(level,counts,d['levels'][level]['object_sha256'])
(stage/'verification.json').write_text(json.dumps(d,indent=2)+'\n')
