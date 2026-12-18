import os,sys,shlex,subprocess,hashlib,json
from pathlib import Path
here=Path('next-scan').resolve()
work=Path(os.environ["WORK"])
deps=Path(os.environ["M"])/'target-closeout/release/deps'
reg=work/'results/regressions'
arm=sys.argv[1]
dst=here/arm
dst.mkdir()
cmd=shlex.split((reg/'jit-proof-tests-build.command').read_text())
cmd=cmd[:cmd.index('--test')]
cmd.remove('dependency='+str(reg))
cmd.pop(cmd.index('-L'))
gpu=deps if arm.startswith("base") else here/"build1"
cmd[next(i for i,x in enumerate(cmd) if x.startswith('mech_gpu='))]='mech_gpu='+str(next(gpu.glob('libmech_gpu-*.rlib')))
for k in ['mech_runtime','mech_stdlib']:
 cmd+=['--extern',k+'='+str(next(deps.glob("lib"+k+'-*.rlib')))]
cmd+=['-C','strip=symbols',str(here/'emit.rs'),'-o',str(dst/'emit')]
(dst/'command').write_text(shlex.join(cmd)+'\n')
with (dst/'build.log').open('xb') as f:
 result=subprocess.run(cmd,cwd=Path(os.environ['MB']),stdout=f,stderr=subprocess.STDOUT)
(dst/'status').write_text(str(result.returncode)+'\n')
result.check_returncode()
def hashfile(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
print(arm,'emitter',hashfile(dst/'emit'),flush=True)
for mode in sys.argv[2:]:
 obj=dst/(mode+'.o')
 args=[str(dst/'emit'),str(work/'relocated/levels/6'),str(obj),mode]
 (dst/(mode+'.command')).write_text(shlex.join(args)+'\n')
 with (dst/(mode+'.log')).open('xb') as f:
  result=subprocess.run(args,cwd=Path(os.environ['MB']),stdout=f,stderr=subprocess.STDOUT)
 (dst/(mode+'.status')).write_text(str(result.returncode)+'\n')
 result.check_returncode()
 print(arm,mode,hashfile(obj),flush=True)
