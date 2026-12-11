import sys,os,subprocess,shlex,time
from pathlib import Path
r,t=map(Path,sys.argv[1:])
t.mkdir(exist_ok=True)
args=shlex.split((r/'regressions/checked-entry-unit-build.command').read_text())
args[-1]=str(t/'checked-entry-unit-tests')
env={**os.environ,'MECH_INLINE_OWNER_RECORDS':'12','CARGO_PKG_VERSION':'0.3.5','CARGO_MANIFEST_DIR':str(Path.cwd()/'hosts/gpu')}
with (t/'build.log').open('wb') as f:
    p=subprocess.run(args,env=env,stdout=f,stderr=subprocess.STDOUT)
if p.returncode:
    print((t/'build.log').read_text()[-1700:]);sys.exit(p.returncode)
for key in ('phases::private::tests::','prefix_masks::','compact_runtime::','compact::checked_entry','compact_invocation','sliding_products::','word_collection_vectors::'):
    with (t/(key+'.log')).open('wb') as f:
        p=subprocess.run([args[-1],key,'--test-threads=1'],env=env,stdout=f,stderr=subprocess.STDOUT)
    print((t/(key+'.log')).read_text()[-950:],flush=True)
    if p.returncode:sys.exit(p.returncode)
