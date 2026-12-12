from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import zlib

job, old, ref = map(Path,sys.argv[1:])
out = job/'slide-correctness'
out.mkdir()
(out/'prefix').touch()
fixtures=json.loads((ref/'level12-fixture-stage/fixtures.json').read_bytes())
controls={row['name']:Path(row['input']) for row in fixtures}
source=controls['prefix-natural-1048576'].read_bytes()
candidate=job/'standard-package/one'
prior=old/'standard-package/one'
observations=[]
for start in (32768,65536):
    for tail in (0,1,4,5,6):
        raw=source[:start+tail]
        data=out/f'input-{len(raw)}'
        data.write_bytes(raw)
        results=[]
        for path in (prior,candidate):
            query=f'{data} {out/"prefix"} 0 0\n'.encode()
            reply=subprocess.run([path,'12'],input=query,capture_output=True,check=True).stdout
            header, payload=reply.split(b'\n',1)
            _,_,m,c,_,_=map(int,header.split())
            assert m+c==len(payload)
            output=payload[:m]
            inflation=zlib.decompressobj(-15)
            assert inflation.decompress(output)+inflation.flush()==raw
            assert inflation.eof and not inflation.unused_data and not inflation.unconsumed_tail
            results.append({'bytes':m,'sha256':sha256(output).hexdigest()})
        assert results[0]==results[1],(len(raw),results)
        observations.append({'window':start,'remaining':tail,'input_sha256':sha256(raw).hexdigest(),'stream':results[0]})
(out/'observations.json').write_text(json.dumps(observations,indent=2)+'\n')
print(f'{len(observations)} exact streams across both slide thresholds')
