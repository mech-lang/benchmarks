"""Uninstrumented development controls. These component relinks cannot become release packages."""
import os,subprocess,sys
from pathlib import Path
from build import PINS,sha,HERE
from record_io import canonical,same,need
import hashlib,json

prior=Path(os.environ["JOB"])
out=Path(os.environ["NEXT"])/"trials"
base=Path(os.environ["OLD"])/'combined'
peer=prior/'pilot'
header=base/'include'
twelve=base/'build/program.o'
six=out/'dev2-adaptive/combined/levels/6/program.o'
allocator=prior/'host-ab1/allocator.o'
def link(label,host,pin):
    dest=out/label
    dest.mkdir()
    required={
     twelve:'26c3a4bd71243186d490042176f49f53435c34dc0d675d523a1da74bde3c0ae6',
     six:'3c4e3a182680599a150c6db7d10c95d489354331973afee0976cef8c92bd38b0',
     allocator:'a5d9dda258e612c25f928f8dd50b3fb2c963de08633d1fa91065630cb049e1ab',
     host:pin,**{peer/path:h for path,h in PINS.items()}}
    for f,h in required.items():
        same(sha(f),h,str(f))
    buildsrc=host.parent/('host/src/lib.rs' if host.name=='host.a' else 'src/lib.rs')
    same(sha(buildsrc),sha(base/'build/src/lib.rs'),'different API layer')
    cmds=[]
    objects=[twelve,six,allocator,host]
    composite=hashlib.sha256(canonical([sha(f) for f in objects]).encode()).hexdigest()
    before={str(p):sha(p) for p in [*required,header/'mechdeflate.h',buildsrc,HERE/'paired.c']}
    def make(src,dst,timed=False):
        testdir=Path(os.environ["MB"])/"libraries/mechdeflate/tests"
        cmd=["cc","-O2","-std=c11","-Werror","-Wall","-Wextra","-I"+str(header),"-I"+str(peer),"-I"+str(testdir),str(src)]
        if timed:
            cmd += [str(peer/o) for o in PINS if o.endswith('.o')]
            cmd+=['-Wl,-map,'+str(dest/'link.map')]
        cmd += [*map(str,objects),"-liconv","-lresolv","-lz","-pthread","-o",str(dest/dst)]
        with (dest/(dst+'.build')).open('xb') as f:
            subprocess.run(cmd,check=True,stdout=f,stderr=subprocess.STDOUT)
        cmds.append(cmd)
    make(HERE/'paired.c','paired',True)
    layout=dest/'link.map'
    need(all(bytes(p) in layout.read_bytes() for p in objects),"link map")
    for f,h in before.items():same(sha(Path(f)),h,'link change')
    receipt=dict(inputs=before,command=cmds[0],worker=sha(dest/'paired'),map=sha(layout),
                 archive=composite,kind="development component hashes, no package",
                 size=(dest/'paired').stat().st_size,compiler=subprocess.check_output(['cc','--version'],text=True))
    (dest/'identity.json').write_text(canonical(receipt)+'\n')
    print(label,sha(dest/'identity.json'),flush=True)
link(sys.argv[1],Path(sys.argv[2]),sys.argv[3])
