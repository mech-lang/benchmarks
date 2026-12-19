"""Collect untimed length-framed streams. Revalidate each against the independent plan."""
from pathlib import Path
import io
import json
import struct
import subprocess
import sys

from datasets import HERE
from record_io import canonical, inflate, load, need, read, same, sha, inventory
from build import sha as file_sha


def packet(meta,raw,pre,idx,offset=0,rounds=12,arm=0):
    same([len(raw),len(pre),sha(raw),sha(pre)],
         [meta["input_bytes"],meta["prefix_bytes"],meta["input_sha256"],meta["prefix_sha256"]],
         "source and prefix")
    return struct.pack("<8I",len(raw),len(pre),meta["capacity"],meta["level"],idx,
                       offset,rounds,arm)+raw+pre


def verify_reply(stream,meta,src,pre,actor):
    header=stream.read(16)
    need(len(header)==16,"missing response")
    size,capacity=struct.unpack("<QQ",header)
    need(len(pre)<size<=capacity==meta["result_capacity"],"output bounds")
    output=stream.read(size)
    need(len(output)==size and output.startswith(pre),"wrong prefix or truncated body")
    body=output[len(pre):]
    inflate(body,src)
    pair=[len(body),sha(body)]
    if actor in meta:
        same(pair,meta[actor],"wrong "+actor+" body "+meta["case"])
    return pair,capacity


def identity(folder,pin):
    spec=load(folder/"identity.json",pin)
    same(file_sha(folder/"paired"),spec["worker"],"worker binary")
    same((folder/"paired").stat().st_size,spec["size"],"worker size")
    same(file_sha(folder/"link.map"),spec["map"],"link map")
    return spec


def capture(folder,pin,rows,dest,actor,keep,*,reference_capacity=None):
    """Only omit body storage for already independently pinned historical cases."""
    worker=identity(folder,pin)
    dest.mkdir()
    arm={"mech":0,"c":2}[actor]
    record=dict(worker=worker["worker"],actor=actor,identity=pin,archive=worker["archive"])
    count=0
    with (dest/"rows.jsonl").open("x") as log,(dest/"stderr").open("xb") as err:
        with subprocess.Popen([folder/"paired","emit",pin],stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,stderr=err) as child:
            try:
                for i,(meta,src,pre) in enumerate(rows):
                    need(keep or actor in meta,"unreferenced output")
                    query=packet(meta,src,pre,i,arm=arm)
                    child.stdin.write(query)
                    child.stdin.flush()
                    # Collect into bytes first only if the framed streams will be retained.
                    if keep:
                        h=child.stdout.read(16)
                        need(len(h)==16,"missing header")
                        n,cap=struct.unpack("<QQ",h)
                        if reference_capacity is not None:
                            meta=reference_capacity(meta,cap)
                        need(n<=cap==meta["result_capacity"],"untrusted length")
                        reply=h+child.stdout.read(n)
                        (dest/f"{i}.raw").write_bytes(reply)
                        stream=io.BytesIO(reply)
                    else:
                        stream=child.stdout
                    result,cap=verify_reply(stream,meta,src,pre,actor)
                    log.write(canonical(dict(record,index=i,query=sha(query),case=meta,
                                             body=result,capacity=cap))+"\n")
                    log.flush()
                    count+=1
                child.stdin.close()
                need(not child.stdout.read(1),"trailing output")
                same(child.wait(timeout=120),0,"worker status")
            except BaseException:
                if child.poll() is None:
                    child.kill()
                raise
    need(count and not read(dest/"stderr"),"empty suite or stderr")
    same(identity(folder,pin),worker,"worker changed")
    print(actor,count,file_sha(dest/"rows.jsonl"),flush=True)


def replay(dest,rows,worker,pin,actor,keep):
    record=dict(worker=worker["worker"],actor=actor,identity=pin,archive=worker["archive"])
    arm={"mech":0,"c":2}[actor]
    lines=read(dest/"rows.jsonl").decode().splitlines()
    need(lines and not read(dest/"stderr"),"empty suite or stderr")
    names=["rows.jsonl","stderr"]
    for i,((m,s,p),line) in enumerate(zip(rows,lines,strict=True)):
        query=sha(packet(m,s,p,i,arm=arm))
        if keep:
            name=f"{i}.raw"
            names.append(name)
            with (dest/name).open("rb") as stream:
                result,cap=verify_reply(stream,m,s,p,actor)
                need(not stream.read(1),"extra bytes")
        else:
            result,cap=m[actor],m["result_capacity"]
        same(line,canonical(dict(record,index=i,query=query,case=m,body=result,capacity=cap)),
             f"unbound {actor} record {i}")
    inventory(dest,names)
