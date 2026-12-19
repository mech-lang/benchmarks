"""Negative controls against parsed records. These are synthetic, never scored."""
import io
import struct
import zlib
from protocol import parse, validate, schedule, ROTATION, sources, PROTOCOL
from datasets import describe
from streams import verify_reply, packet
from record_io import sha, need

def test():
    source,pre=b"raw sample",b"ABC"
    m=describe(12,"tests","fixtures","mutants",source,pre,400)
    body=zlib.compress(source,wbits=-15)
    m["mech"]=[len(body),sha(body)]
    m["c"]=[42,"a"*64]
    pin="d"*64
    entry=dict(index=0,offset=0,rounds=4)
    stamp=f"case 0 12 0 4 10 3 400 400 {sha(source)} {sha(pre)}"
    def verify(when):
        return [f"{when} {i} 400 {m[k][0]} {m[k][1]}" for i,k in enumerate(("mech","mech","c","c"))]
    group=[]
    n=512
    for r in range(4):
        for j,x in enumerate(ROTATION):
            role=(x+r)%4
            total=(m["mech" if role<2 else "c"][0]+len(pre))*n
            group.append(f"batch {r} {j} {role} {n} {total} {1000+r+j} 0 1")
    raw=[f"run {pin} paired",stamp,*verify("pre"),*group,*verify("post"),stamp]
    def check(lines):
        return list(parse(("\n".join(lines)+"\n").encode(),pin,"paired",[m],[entry],0))
    need(len(check(raw))==4,"baseline")
    count=0
    def reject(func):
        nonlocal count
        try:
            func()
        except ValueError:
            count+=1
            return
        raise ValueError("admitted mutation "+str(count))
    for change in (raw[:-1],raw+[raw[0]],raw[:8]+raw[9:],raw[:8]+raw[7:],
                   raw[:8]+[raw[9],raw[8]]+raw[10:]):
        reject(lambda:check(change))
    for old,new in [(sha(source),"f"*64),(sha(pre),"b"*64),(sha(body),"a"*64),
                    (pin,"9"*64),(" 12 0 4"," 6 0 4"),(" 400 "," 401 "),
                    (" 10 3 "," 10 4 "),("batch 0 0 0","batch 0 0 1"),
                    (" 512 "," 513 "),(" 1000"," 0"),(" 1000"," -1"),
                    (" 1000"," 1.0"),(" 1000"," 01000"),(" 1000"," NaN"),(" 1000 0 1"," 1000 -1 1"),(" 1000 0 1"," 1000 0 0")]:
        reject(lambda:check([s.replace(old,new) for s in raw]))
    query=packet(m,source,pre,0)
    need(bool(query),"query")
    reject(lambda:packet(m,source,pre[::-1],0))
    def reply(data):
        return io.BytesIO(struct.pack("<QQ",len(data),400)+data)
    verify_reply(reply(pre+body),m,source,pre,"mech")
    for b in (pre+body+b"!",pre+body[:-1],pre+b"x",pre[::-1]+body):
        reject(lambda:verify_reply(reply(b),m,source,pre,"mech"))
    plan=dict(protocol=PROTOCOL,run=pin,cases=[m],workers={k:dict(identity=pin,digest=pin,archive=pin,size=3) for k in "AB"},seed=5,
              cold=True,generator=sources(),dataset="negative",schedule=list(schedule([m],5)))
    validate(plan,[m])
    reject(lambda:validate({**plan,"cases":[]},[m]))
    reject(lambda:validate({**plan,"schedule":plan["schedule"][::-1]},[m]))
    reject(lambda:validate({**plan,"cold":1},[m]))
    reject(lambda:validate({**plan,"generator":{}},[m]))
    for change in [dict(identity=""),dict(digest="g"*64),dict(archive=None),
                   dict(size=True),dict(size=0),dict(other=0)]:
        bad={**plan["workers"],"A":{**plan["workers"]["A"],**change}}
        reject(lambda:validate({**plan,"workers":bad},[m]))
    need(count==36,"negative inventory")
    print(count,"synthetic protocol mutations rejected")


if __name__=="__main__":
    test()
