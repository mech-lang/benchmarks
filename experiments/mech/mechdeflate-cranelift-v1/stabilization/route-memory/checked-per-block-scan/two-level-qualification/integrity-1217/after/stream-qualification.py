"""Independent zlib check and byte identity against the original package on a new development draw."""
import hashlib, os, sys, subprocess, json, csv, zlib, secrets, struct, io, random
from pathlib import Path
from support import sha, checked, same, write, read, require
p=Path
def sample(seed):
 rng=random.Random(seed)
 for n in [*range(48),*(2**k+d for k in range(6,19) for d in (-2,-1,0,1,2)),2**20-1,2**20,2**20+1,2**20*2+17]:
  yield 'raw',rng.randbytes(n)
  period=rng.randrange(1,512)
  pattern=rng.randbytes(period)
  yield 'period', (pattern*((n+period-1)//period))[:n]
  yield 'skewed',rng.randbytes(n).translate(bytes([min(k//20,7) for k in range(256)]))
  if n>=100:
   cut=rng.randint(30,n-30)
   yield 'transition',rng.randbytes(cut)+bytes(n-cut)
def main(level,root,base,proposed):
 root.mkdir()
 inputs=[p(__file__).resolve(),base,proposed]
 spec=dict(level=level,workers={str(f):sha(f) for f in inputs},policy='same bytes and exact end, reject any disagreement')
 write(root/'spec.json',spec)
 seed=secrets.token_hex(24)
 write(root/'draw.json',dict(seed=seed,protocol=sha(root/'spec.json')))
 rows=list(sample(seed))
 require(len(rows)>400,'empty panel')
 packet=b''.join(struct.pack('<I',len(t))+t for _,t in rows)
 streams=[]
 for bin,role in [(base,'baseline'),(proposed,'candidate')]:
  checked(bin,spec['workers'][str(bin)])
  with (root/(role+'.stderr')).open('xb') as err:
   r=subprocess.run([str(bin.resolve()),str(level)],input=packet,stderr=err,stdout=subprocess.PIPE,timeout=240)
  write(root/(role+'.json'),dict(exit=r.returncode,sha256=hashlib.sha256(r.stdout).hexdigest()))
  require(r.returncode==0,'program failed')
  require((root/(role+'.stderr')).stat().st_size==0,'unexpected stderr')
  checked(bin,spec['workers'][str(bin)])
  streams.append(io.BytesIO(r.stdout))
 fails=0
 with (root/'rows.csv').open('x') as out:
  table=csv.writer(out)
  table.writerow(['case','kind','length','input','before','after','valid_before','valid_after','equal'])
  for i,(name,src) in enumerate(rows):
   pieces=[];valid=[]
   for buf in streams:
    n,=struct.unpack('<I',buf.read(4))
    word=buf.read(n)
    same(len(word),n,'stream length')
    z=zlib.decompressobj(-15)
    try:
     decoded=z.decompress(word,len(src)+1)
     valid.append(decoded==src and z.eof and not z.unused_data and not z.unconsumed_tail)
    except zlib.error:valid.append(False)
    pieces.append(word)
   h=lambda b:hashlib.sha256(b).hexdigest()
   table.writerow([i,name,len(src),h(src),*map(h,pieces),*valid,pieces[0]==pieces[1]])
   fails+=not all(valid) or pieces[0]!=pieces[1]
  for buf in streams:require(buf.read()==b'','trailing reply')
 print(len(rows),'cases',fails,'mismatches')
 require(fails==0,'output regression')
if __name__=='__main__':main(int(sys.argv[1]),*map(p,sys.argv[2:]))
