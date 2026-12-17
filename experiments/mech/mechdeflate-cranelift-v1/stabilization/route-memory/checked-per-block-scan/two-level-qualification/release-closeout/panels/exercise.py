"""Run the real C consumers on a diagnostic archive without issuing a release receipt."""
from pathlib import Path
import subprocess
import sys
from checks import CONSUMERS
from support import AUX,read,same,sha,checked,write,files,require

def exercise(compiler,pkg,corpus,out):
    out.mkdir()
    archive=pkg/'lib/libmechdeflate.a'
    manifest=read(pkg/'manifest.json')
    digest=manifest['archive_sha256']
    checked(archive,digest)
    index=files(pkg)
    del index['manifest.json']
    same(index,manifest['files_sha256'],'package files')
    tests=compiler/'libraries/mechdeflate/tests'
    stack=[manifest['levels'][k]['module']['native_stack_bytes'] for k in ('6','12')]
    args={'production-consumer':[],'bounded':[corpus/'x-ray',corpus/'xml'],'stack-boundary':[],'boundaries':stack}
    for name,source in CONSUMERS.items():
        src=(tests if name=='production-consumer' else AUX)/source
        exe=out/name
        link=['cc','-std=c11','-O2','-Wall','-Wextra','-Werror',f'-I{pkg}/include',f'-I{tests}',
              src,archive,'-liconv','-lresolv','-lz','-pthread','-o',exe]
        write(out/(name+'.link.json'),list(map(str,link)))
        with (out/(name+'.build.log')).open('xb') as log:
            subprocess.run(link,stdout=log,stderr=subprocess.STDOUT,check=True)
        cmd=list(map(str,[exe,*args[name]]))
        write(out/(name+'.json'),dict(binary=sha(exe),archive=digest,source=sha(src),command=cmd))
        with (out/(name+'.log')).open('xb') as log:
            subprocess.run(cmd,cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=240)
        checked(archive,digest)
        print(name,'ok',flush=True)


if __name__=='__main__':
    exercise(*(Path(x).resolve() for x in sys.argv[1:]))
