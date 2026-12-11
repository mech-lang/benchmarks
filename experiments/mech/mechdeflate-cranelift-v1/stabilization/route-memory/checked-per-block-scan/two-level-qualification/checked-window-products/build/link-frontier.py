import sys,json,shlex,subprocess
from pathlib import Path
r,t=map(Path,sys.argv[1:])
obj=[x for x in map(json.loads,(t/'build.jsonl').read_text().splitlines()) if x.get('reason')=='compiler-artifact' and x['target']['name']=='mech_gpu']
gpu,=[f for x in obj for f in x['filenames'] if f.endswith('.rlib')]
args=shlex.split((r/'file-forms/build.command').read_text())
args=['mech_gpu='+gpu if x.startswith('mech_gpu=') else x for x in args]
args[-1]=str(t/'frontier')
(t/'frontier.command').write_text(shlex.join(args)+'\n')
subprocess.run(args,check=True,stderr=(t/'frontier.log').open('wb'))
