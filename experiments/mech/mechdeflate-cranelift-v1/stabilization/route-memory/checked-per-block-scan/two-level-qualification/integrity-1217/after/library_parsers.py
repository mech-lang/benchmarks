"""Build separate diagnostic Mech variants with the original compiler and limits."""
from pathlib import Path
from hashlib import sha256
from difflib import unified_diff
import subprocess,os,json,sys
lib=Path(os.environ['M0'])/'libraries/mechdeflate'
exe=lib.parents[1]/'target-closeout/release/mech'
work=Path('parser-libraries').resolve()
work.mkdir()
s=subprocess.check_output([sys.executable,lib/'assemble-level6.py'])
assert s==Path('dev-unchanged/levels/6/source.mec').read_bytes()
def case(text,regular):
    tag='  reference := length > 1048576u64 || broad'
    assert text.count(tag)==1
    return text.replace(tag, '  reference := '+regular)
def sha(p):return sha256(p.read_bytes()).hexdigest()
initial=s.decode()
for name,text in [('indexed',case(initial,'broad && length <= 65538u64')),
                  ('reference',case(initial,'length > 65538u64 || broad'))]:
    p=work/name
    p.mkdir()
    f=p/'mechdeflate_level6.mec'
    f.write_text(text)
    (p/'treatment.diff').write_text(''.join(unified_diff(initial.splitlines(True),text.splitlines(True))))
    config=lib/'level6.mcfg'
    limits=lib/'level6-native-compile-limits.json'
    cmd=[exe,'--no-config','build',f,'--backend','cranelift','--emit','compact-library','--compiler-config',config,'--native-compile-limits',limits,'--out',p/'module']
    info={'argv':list(map(str,cmd)),'inputs':{str(k):sha(k) for k in (exe,f,config,limits)}}
    (p/'input.json').write_text(json.dumps(info,indent=1))
    with (p/'build.log').open('xb') as dest: result=subprocess.run(cmd,cwd=lib.parents[1],stdout=dest,stderr=subprocess.STDOUT)
    (p/'status.txt').write_text(str(result.returncode)+'\n')
    print(name,result.returncode,flush=True)
