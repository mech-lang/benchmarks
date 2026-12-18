"""Exposed transfer tests for different logical scan extents inside longer input buffers."""
import os,sys,json,io,subprocess
from pathlib import Path
from random import Random
from datasets import describe,development
from streams import packet,verify_reply,identity
from record_io import need,read,sha,same,canonical
HERE=Path(__file__).resolve().parent
CONTROL="43a448cc04bd870d0d6474debaa89c7ba6ddac0444f12592cc3dd4bfe44ab5e2"
def extra():
    for j,bits in enumerate((3,4,6)):
        for i,n in enumerate((9216,13753,21001,29952,32768,37917,48712,61440)):
            rng=Random(202612180000+n+bits)
            def alphabet(count):
                return bytes(32+rng.getrandbits(bits) for _ in range(count))
            s=alphabet(n)+rng.randbytes(69120+563*j+31*i)+alphabet(5000+135*i)
            p=rng.randbytes((0,11,53)[j])
            yield describe(6,"extent","mixed",f"span-{bits}-{n}",s,p,2*len(s)+512+len(p)),s,p
def samples(brief,stage):
    for m,s,p in development(brief,stage):
        if m["level"]==6 and m["panel"]=="main" and m["study"]!="silesia":yield m,s,p
    rows=json.loads(read(HERE/'answers.json',(HERE/'answers.pin').read_text().strip()))
    for (meta,s,p),saved in zip(extra(),rows,strict=True):
        same(meta,{k:v for k,v in saved.items() if k not in ('mech','c')},'generator')
        yield saved,s,p
if __name__=="__main__":
    root=Path("trials/after-base-link").resolve()
    identity(root,CONTROL)
    data=[]
    for i,(m,s,p) in enumerate(extra()):
        for role,actor in [(0,'mech'),(2,'c')]:
            proc=subprocess.run([root/'paired','emit',CONTROL],input=packet(m,s,p,i,arm=role),capture_output=True,check=True)
            response=io.BytesIO(proc.stdout)
            result,_=verify_reply(response,m,s,p,actor)
            need(not response.read() and not proc.stderr,"extra bytes")
            m[actor]=result
        data.append(m)
    identity(root,CONTROL)
    same(len(data),24,'new controls')
    with (HERE/'answers.json').open('x') as f:f.write(canonical(data)+'\n')
    pin=sha(read(HERE/'answers.json'))
    with (HERE/'answers.pin').open('x') as f:f.write(pin+'\n')
    print(pin)
