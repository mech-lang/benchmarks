from pathlib import Path
import shlex,sys,subprocess,os,time
release,port,trial=map(Path,sys.argv[1:4])
trial.mkdir(exist_ok=True)
forms=release/'file-forms'
env={**os.environ,'CARGO_PKG_VERSION':'0.3.5','CARGO_MANIFEST_DIR':str(Path.cwd()/'hosts/gpu')}
def run(tag,args):
    t=time.monotonic()
    print(tag,'starting',flush=True)
    (trial/(tag+'.command')).write_text(shlex.join(args)+'\n')
    with (trial/(tag+'.log')).open('wb') as log:
        p=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,env=env)
    print(tag,p.returncode,round(time.monotonic()-t,2),flush=True)
    if p.returncode:
        print((trial/(tag+'.log')).read_text()[-1450:]);sys.exit(p.returncode)
def command(path):
    return shlex.split(path.read_text())
if not (trial/'frontier').exists():
    gpu=command(port/'sample-tile-1/gpu-link.command')
    gpu[-1]=str(trial/'libmech_gpu.rlib')
    run('gpu',gpu)
    cli=command(forms/'build.command')
    cli=[('mech_gpu='+gpu[-1] if cmd.startswith('mech_gpu=') else cmd) for cmd in cli]
    cli[-1]=str(trial/'frontier')
    run('frontier',cli)
for level in sys.argv[4:]:
    args=command(forms/('level'+level)/'source/command')
    args[0]=str(trial/'frontier')
    out=trial/('level'+level)
    out.mkdir(exist_ok=True)
    args[-2]=str(out)
    run('level'+level,args)
