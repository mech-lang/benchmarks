"""Count static call sites in the linked invoke body, excluding the full adapter."""
import re,sys,subprocess,collections
from pathlib import Path
text=subprocess.check_output(['otool','-tv','-p','_mechdeflate_invoke_v1',sys.argv[1]],text=True)
lines=text.split('_mechdeflate_invoke_v1:\n',1)[-1].splitlines()
body=[]
for line in lines:
 if line.endswith(':') and not re.match('[0-9a-f]{16}',line):break
 if not re.match('[0-9a-f]{16}',line):continue
 body.append(line)
if not body:raise ValueError('invoke body')
Path(sys.argv[2]).write_text('\n'.join(body)+'\n')
print('Instructions',len(body))
calls=[line for line in body if re.search(r'\sbl(r)?\s',line)]
for name in ('has_active_scope','copy_bytes','copy_short_bytes','invoke_owned','drop_in_place','charge_compute_with_limit','library_error'):
 print(name,sum(name in line for line in calls))
print('Indirect calls',sum('blr' in line for line in calls))
