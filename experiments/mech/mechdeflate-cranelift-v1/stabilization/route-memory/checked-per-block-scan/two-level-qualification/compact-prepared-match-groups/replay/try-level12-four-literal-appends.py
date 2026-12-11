from pathlib import Path
import os, re, shlex, shutil, subprocess, sys

scratch, previous, out=map(Path,sys.argv[1:4])
out.mkdir()
source=Path.cwd()/'libraries/mechdeflate'
shutil.copytree(source/'profiles',out/'profiles')
cfg=(source/'compiler.mcfg').read_text()
symbol='mech_compact_numeric_3009_no_growth_composed'
matcher=re.compile(r'      \{\n        symbol: :'+symbol+r'\n        path: [^\n]+\n        sha256: [^\n]+\n      \}\n')
cfg,count=matcher.subn('',cfg)
assert count==2
flag='    { name: "MECH_CHECKED_APPEND_RUN" value: "1" }\n'
assert cfg.count(flag)==1
cfg=cfg.replace(flag,flag+'    { name: "MECH_COMPACT_GROUP_FOUR_LITERAL_APPENDS" value: "1" }\n')
(out/'compiler.mcfg').write_text(cfg)
args=shlex.split((scratch/'scoped-history-probe/level12.command').read_text())
args[0]=str(previous/'inspect-frontier')
args[1]=str(out/'compiler.mcfg')
args[-2]=str(out)
(out/'compile.command').write_text(shlex.join(args)+'\n')
env=dict(os.environ,MECH_TRIAL_REGISTER_DUMP=str(out/(symbol+'.vcode')))
with (out/'compile.log').open('wb') as log:
    r=subprocess.run(args,env=env,stdout=log,stderr=subprocess.STDOUT)
if r.returncode:
    print((out/'compile.log').read_text()[-4300:],flush=True)
sys.exit(r.returncode)
