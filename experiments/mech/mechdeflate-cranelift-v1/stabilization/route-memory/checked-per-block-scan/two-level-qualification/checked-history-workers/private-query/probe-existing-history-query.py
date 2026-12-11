
from pathlib import Path
import shlex, subprocess, sys

s=Path(__file__).parent
out,level6=map(Path,sys.argv[1:])
out.mkdir()
b=s/'scoped-history-probe'
prepared=out/'query.mec'
body=level6.read_text().rstrip()
definition,root=body.rsplit('\n',1)
assert root=='deflate-compress-level6-into(input<[u8]>, output<[u8]>)'
query=r'''
prepared-history-query(input<[u8]>, links<[u16]:1,98304>, position<u64>, through<u64>, floor<u64>) => (out<u64>) :=
  length := sequence/length(input)
  complete := (length >= 258u64? | true => position <= length - 258u64 | false => false)
  current := (position >= 32768u64) && (position < through) && (through <= length)
  out := ((complete && current && floor < 65u64)?
    | true => level6-window-find-full(links, through, input, position, floor, 35u64)
    | false => 0u64).

prepared-history-query(input<[u8]>, links<[u16]:1,98304>, position<u64>, through<u64>, floor<u64>)
'''
prepared.write_text(definition+'\n'+query)
args=shlex.split((b/'frontier.command').read_text())
source=Path(args[-3])
local=out/'query-probe.rs'
local.write_text(source.read_text().replace('emit_checked_compact_library_object','emit_checked_compact_object'))
relative=Path('cli/command/config.rs')
(out/relative).parent.mkdir(parents=True)
(out/relative).write_bytes((source.parent/relative).read_bytes())
args[-3]=str(local); args[-1]=str(out/'query-probe')
with (out/'build.log').open('wb') as log:
    p=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
if p.returncode:
    print((out/'build.log').read_text()[-2000:])
    sys.exit(p.returncode)
command=shlex.split((b/'level6.command').read_text())
command[0]=str(out/'query-probe')
command[2]=str(prepared)
command[-2]=str(out)
(out/'query.command').write_text(shlex.join(command)+'\n')
with (out/'run.log').open('wb') as log:
    p=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
print('query checked',p.returncode)
print('\n'.join((out/'run.log').read_text().splitlines()[-8:]))
