"""Link a bad copy of one real module at a time. Never change a measured library."""
from pathlib import Path
import subprocess
import sys
from support import require,sha,write


def test(package,objects,out):
    out.mkdir()
    archive = package/'lib/libmechdeflate.a'
    inputs = {0:None,6:objects/'levels/6/program.o',12:objects/'build/program.o'}
    for level,source in inputs.items():
        args = []
        if source:
            data = source.read_bytes()
            magic = b'MECHCOMPACTMODV2'
            require(data.count(magic)==1,'module marker')
            bad = out/f'bad-{level}.o'
            bad.write_bytes(data.replace(magic,b'MECHCOMPACTMODV0'))
            args.append(bad)
        exe = out/f'test-{level}'
        cmd = ['cc','-std=c11','-O2','-Wall','-Wextra','-Werror','-pthread',
               '-I'+str(package/'include'),Path(__file__).parent/'concurrent.c',*args,
               archive,'-liconv','-lresolv','-o',exe]
        write(out/f'{level}.json',dict(command=list(map(str,cmd)),archive=sha(archive)))
        subprocess.run(cmd,check=True)
        subprocess.run([exe,str(level)],check=True,timeout=20)
        print('linked',level,sha(exe),flush=True)


if __name__=='__main__':
    test(*(Path(x).resolve() for x in sys.argv[1:]))
