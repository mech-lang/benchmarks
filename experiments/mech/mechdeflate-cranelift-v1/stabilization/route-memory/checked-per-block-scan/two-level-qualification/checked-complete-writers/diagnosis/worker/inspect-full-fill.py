import shlex,subprocess,sys
from pathlib import Path
import shutil
root=Path(__file__).parent
t=root/'complete-writers'
folder=root/'complete-fill-layout'
folder.mkdir(exist_ok=True)
args=shlex.split((t/'frontier.command').read_text())
src=Path(args[-3])
assert src.name=='frontier.rs'
(folder/'frontier.rs').write_bytes(src.read_bytes())
cfgpath=Path('cli/command/config.rs')
cfg=(src.parent/cfgpath).read_text()
cfg=cfg.replace('let compiler = NativeCompilerConfiguration::capture(','''let mut legacy = legacy;
        legacy.insert("MECH_INSPECT_OPTIMIZED_PHASE_CLIF".to_owned(), std::env::var("INSPECT_TARGET").unwrap());
        let compiler = NativeCompilerConfiguration::capture(''')
(folder/cfgpath).parent.mkdir(parents=True,exist_ok=True)
(folder/cfgpath).write_text(cfg)
args[-3]=str(folder/'frontier.rs')
args[-1]=str(folder/'frontier')
with (folder/'build.log').open('wb') as out:subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,check=True)
args=shlex.split((t/'level6.command').read_text())
args[0]=str(folder/'frontier');args[-2]=str(folder)
import os
env={**os.environ,'INSPECT_TARGET':str(folder/'mech_compact_numeric_25727_vector.clif')}
with (folder/'run.log').open('wb') as out:subprocess.run(args,env=env,stdout=out,stderr=subprocess.STDOUT,check=True)
assert (folder/'diagnostic.o').read_bytes()==(t/'level6/diagnostic.o').read_bytes()
print('Inspection produced identical checked object')
