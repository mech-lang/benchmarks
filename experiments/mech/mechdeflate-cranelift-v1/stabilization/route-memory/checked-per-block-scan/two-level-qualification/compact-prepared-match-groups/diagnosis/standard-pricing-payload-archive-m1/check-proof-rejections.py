from pathlib import Path
import json
import subprocess
import sys

run, inspector, limits = map(Path, sys.argv[1:])
out={}
for mutation in ('changed-reversal-mask','changed-pending-bits'):
    folder=run/mutation
    assert not (folder/'diagnostic.o').exists()
    with (folder/'compile.log').open('w') as log:
        process=subprocess.run([inspector,folder/'compiler.mcfg',folder/'mechdeflate.mec',limits,folder,'source'],
                               stdout=log,stderr=subprocess.STDOUT)
    lines=(folder/'compile.log').read_text().splitlines()
    assert process.returncode==1 and not (folder/'diagnostic.o').exists(),(mutation,process.returncode)
    assert 'whole-entry work and heap ownership' in lines[-1],(mutation,lines[-1])
    out[mutation]={'exit':process.returncode,'object_emitted':False,'reason':lines[-1]}
(run/'proof-rejections.json').write_text(json.dumps(out,indent=2)+'\n')
print('Both changed proofs were rejected before object emission')
