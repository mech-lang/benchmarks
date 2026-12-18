from pathlib import Path
import os,shlex,sys,subprocess,hashlib,json
here=Path(__file__).resolve().parent
out=here/'demand'/sys.argv[1]
out.mkdir()
source=here.parent/'trials/after-demand/gpu'
cmd=shlex.split((Path(os.environ['WORK'])/'results/regressions/checked-entry-unit-build.command').read_text())
if cmd[-3:-1]!=['hosts/gpu/src/lib.rs','-o']:raise ValueError(cmd[-3:])
cmd[-3]=str(source/'src/lib.rs')
cmd[-1]=str(out/'unit')
env={k:v for k,v in os.environ.items() if not k.startswith("MECH_")}
env.update(CARGO_BUILD_JOBS="1", CARGO_PKG_VERSION="0.3.5", CARGO_MANIFEST_DIR=str(source))
def run(name,args):
    (out/(name+'.command')).write_text(shlex.join(args)+'\n')
    with (out/(name+'.log')).open('xb') as f:
        result=subprocess.run(args,cwd=Path(os.environ['MB']),env=env,stdout=f,stderr=subprocess.STDOUT)
    (out/(name+'.exit')).write_text(str(result.returncode)+'\n')
    result.check_returncode()
run("build",cmd)
(out/"unit.sha256").write_text(hashlib.file_digest((out/"unit").open("rb"),"sha256").hexdigest()+"\n")
run("tests",[cmd[-1],"--test-threads=1","sliding_history","indexed_history","bounded_tests","owner_registry","sliding_match_groups"])
log=(out/'tests.log').read_text()
if "alternate_route_never_reserves_scratch_and_retry_releases_every_claim ... ok" not in log:raise ValueError('new test missing')
print(log.splitlines()[-2])
