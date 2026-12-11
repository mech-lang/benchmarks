
from hashlib import sha256
from pathlib import Path
import itertools
import json
import subprocess
import sys
import zlib

root = Path(__file__).parent
out = root / sys.argv[3]
ref = Path(sys.argv[1])
release = Path(sys.argv[2])
verify = json.loads((release/"level6-full/verified.json").read_bytes())["silesia"]
corpus = json.loads((ref/"silesia/corpus.json").read_bytes())["files"]
first_order = sys.argv[4]
names = sys.argv[5:]
assert len(set(names)) == len(names)
baseline_file = out/"x-ray.raw"
result = {}

def read(meta, payload, file, order):
    serial,grouped,peer,length,calls,hits,tokens=map(int,meta.split())
    assert len(payload)==length
    digest=sha256(payload).hexdigest()
    assert verify[file]["mech"] == verify[file]["libdeflate"] == dict(bytes=length,sha256=digest)
    decoder=zlib.decompressobj(-15)
    raw=decoder.decompress(payload)+decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    assert sha256(raw).hexdigest()==corpus[file]["sha256"]
    result[file]=dict(order=order,serial_ns=serial,grouped_ns=grouped,libdeflate_ns=peer,
                       calls=calls,hits=hits,tokens=tokens,bytes=length,sha256=digest,inflated=True)

if baseline_file.is_file():
    with baseline_file.open("rb") as f:
        read(f.readline(), f.read(), "x-ray", first_order)
    assert "x-ray" not in names

orders=["gcs","csg","scg","gsc","cgs","sgc"]
with (out/"run.stderr").open("wb") as error, subprocess.Popen(
    [out/"driver"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=error
) as proc:
    for i,file in enumerate(names):
        if file not in corpus:
            raise ValueError(file)
        p=ref/"silesia"/file
        assert sha256(p.read_bytes()).hexdigest()==corpus[file]["sha256"]
        order=orders[i%len(orders)]
        proc.stdin.write(f"{order} {p.as_posix()}\n".encode())
        proc.stdin.flush()
        line=proc.stdout.readline()
        assert line, f"{file} exited {proc.poll()}"
        length=int(line.split()[3])
        read(line,proc.stdout.read(length),file,order)
        (out/"observations.json").write_text(json.dumps(result,indent=2)+"\n")
        print(file,json.dumps({k:result[file][k] for k in ["serial_ns","grouped_ns","libdeflate_ns","hits","tokens"]}),flush=True)
    proc.stdin.close()
    assert proc.wait()==0
if len(result)==len(corpus):
    totals={k:sum(row[k] for row in result.values()) for k in
            ["serial_ns","grouped_ns","libdeflate_ns","calls","hits","tokens"]}
    totals["wins"]=sum(row["grouped_ns"]<row["libdeflate_ns"] for row in result.values())
    (out/"totals.json").write_text(json.dumps(totals,indent=2)+"\n")
    print(totals)
