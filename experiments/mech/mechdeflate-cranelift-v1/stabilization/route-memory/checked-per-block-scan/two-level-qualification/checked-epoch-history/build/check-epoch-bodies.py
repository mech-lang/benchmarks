"""Compare the three AArch64 fills in an unmodified combined package."""
from pathlib import Path
from hashlib import sha256
import subprocess,sys,struct,json,re
package,facts,out=map(Path,sys.argv[1:])
manifest=json.loads((package/'manifest.json').read_bytes())
proof,=json.loads(facts.read_bytes()).values()
path=package/'levels/6/program.o'
data=path.read_bytes()
obj=sha256(data).hexdigest()
assert obj==manifest['files_sha256']['levels/6/program.o']
assert sha256((package/'lib/libmechdeflate.a').read_bytes()).hexdigest()==manifest['archive_sha256']
headers=sorted(fill['header'] for fill in proof['fills'].values())
assert len(set(headers))==len(headers)==3
nm=subprocess.check_output(['nm','-n',path]).decode()
symbols=[(int(a,16),name) for a,name in re.findall(r'^([0-9a-f]+) [tT] (\S+)$',nm,re.M)]
assert struct.unpack_from('<II',data)==(0xfeedfacf,0x0100000c)
offset=32
sections=[]
for _ in range(struct.unpack_from('<I',data,16)[0]):
    kind,size=struct.unpack_from('<II',data,offset)
    if kind==0x19:
        for index in range(struct.unpack_from('<I',data,offset+64)[0]):
            sec=offset+72+index*80
            if data[sec:sec+16].rstrip(b'\0')==b'__text':
                sections.append(struct.unpack_from('<QQIIII',data,sec+32))
    offset+=size
(base,size,raw,align,reloff,count),=sections
relocs={struct.unpack_from('<I',data,reloff+i*8)[0] for i in range(count)}
rows=[]
for h in headers:
    name=f'_mech_compact_numeric_{h}_vector'
    i,=[i for i,(_,sym) in enumerate(symbols) if sym==name]
    start=symbols[i][0]-base
    end=symbols[i+1][0]-base
    assert 0<=start<end<=size and (end-start)%4==0
    assert not any(start<=r<end for r in relocs)
    words=[v[0] for v in struct.iter_unpack('<I',data[raw+start:raw+end])]
    if not rows:ref=words
    assert len(words)==len(ref)
    changed=[]
    for j,(x,y) in enumerate(zip(ref,words)):
        if x==y:continue
        # MOVZ Xd, #imm16. Destination, width and shift must be identical.
        assert x&0xffe00000==y&0xffe00000==0xd2800000
        assert x&31==y&31
        old=(x>>5)&65535
        new=(y>>5)&65535
        assert 0<=old-headers[0]==new-h<1024
        changed.append((j*4,old-headers[0]))
    rows.append(dict(header=h,name=name,aligned_span_bytes=end-start,changed_immediates=changed))
assert len(rows[1]['changed_immediates'])==64 and rows[1]['changed_immediates']==rows[2]['changed_immediates']
out.write_text(json.dumps(dict(archive=manifest['archive_sha256'],object=obj,functions=rows),indent=2)+'\n')
print('Three aligned fill bodies have identical instructions except for 64 header-relative immediates in each comparison.')
