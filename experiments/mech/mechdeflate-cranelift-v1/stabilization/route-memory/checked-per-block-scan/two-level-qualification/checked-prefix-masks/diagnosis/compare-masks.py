"""Compare the AArch64 objects in two extracted release packages."""
from pathlib import Path
import hashlib, json, re, subprocess, sys
before,after,dest=map(Path,sys.argv[1:])
def obj(p):
    asm=subprocess.check_output(['otool','-tvV',p],text=True)
    label=None
    counters={'bic':0,'mov_56':0,'mov_neg256':0}
    by_name={}
    for line in asm.splitlines():
        if line.endswith(':'):
            label=line[:-1]
            continue
        fields=line.split()
        if len(fields)<3 or not re.fullmatch('[0-9a-f]{16}',fields[0]):continue
        if fields[1]=='bic':key='bic'
        elif re.fullmatch(r'mov\s+x\d+, #0x38',' '.join(fields[1:])):key='mov_56'
        elif re.fullmatch(r'mov\s+x\d+, #-0x100',' '.join(fields[1:])):key='mov_neg256'
        else:continue
        assert label
        counters[key]+=1
        f=by_name.setdefault(label,dict.fromkeys(counters,0))
        f[key]+=1
    return dict(object_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                counts=counters,by_symbol=by_name)
mask=(1<<64)-1
widths=[*range(128),mask,mask-1,1<<63]
for width in widths:
    shift=width*8
    left=mask>>((56-shift)&63)
    right=~(-256<<(shift&63))&mask
    assert left==right
results={'widths_checked':len(widths),'levels':{}}
for level in ['6','12']:
    x,y=[obj((root/'levels'/level if level=='6' else root/'build')/'program.o') for root in (before,after)]
    same=x['object_sha256']==y['object_sha256']
    if level=='6':
        assert x['counts']==dict(bic=30,mov_56=4,mov_neg256=0),x['counts']
        assert y['counts']==dict(bic=34,mov_56=0,mov_neg256=4),y['counts']
        for key in ('mov_56','mov_neg256'):
            z=x if key=='mov_56' else y
            assert sorted(d[key] for d in z['by_symbol'].values() if d[key])==[2,2]
    else:assert same
    results['levels'][level]=dict(before=x,after=y,identical=same)
    print(level,x['counts'],y['counts'],same)
dest.write_text(json.dumps(results,indent=2)+'\n')
