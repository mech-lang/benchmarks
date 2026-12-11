from pathlib import Path
import json,os,subprocess,sys
from hashlib import sha256
from statistics import median
import zlib

reference, baseline, candidate, out = map(Path,sys.argv[1:])
out.mkdir()
cases=json.loads((reference/"silesia/corpus.json").read_text())["files"]
frozen=json.loads((reference/"level12-reference.json").read_text())["silesia_independent_inflation"]
prefix=reference/"level6/silesia/empty-prefix"

def observe(child,name,slot,data):
    child.stdin.write(f"{reference/'silesia'/name} {prefix} 0 {slot}\n".encode())
    child.stdin.flush()
    mt,ct,ml,cl,mc,cc=map(int,child.stdout.readline().split())
    row={"first":"libdeflate" if slot else "mech","mech_ns":mt,"libdeflate_ns":ct,
         "mech_cpu_ns":mc,"libdeflate_cpu_ns":cc}
    for size,role in ((ml,"F"),(cl,"libdeflate")):
        raw=child.stdout.read(size)
        assert {"bytes":len(raw),"sha256":sha256(raw).hexdigest()}==frozen[name][role]
        inflate=zlib.decompressobj(-15)
        assert inflate.decompress(raw)+inflate.flush()==data
        assert inflate.eof and not inflate.unused_data and not inflate.unconsumed_tail
    return row

rows={}
with subprocess.Popen([baseline,"12"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as old, \
     subprocess.Popen([candidate,"12"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as new:
    actors={"archive":old,"candidate":new}
    for index,name in enumerate(("x-ray","sao","mr")):
        data=(reference/"silesia"/name).read_bytes()
        assert sha256(data).hexdigest()==cases[name]["sha256"]
        samples=[]
        reps=4 if name=="x-ray" else 2
        for i in range(reps+1):
            order=("archive","candidate") if (i+index)%2 else ("candidate","archive")
            if i==0 and index==0:
                order=("archive","candidate")
            slot=(i+index)%2
            samples.append({"warmup":i==0,"order":order,"runs":{actor:observe(actors[actor],name,slot,data) for actor in order}})
        rows[name]=samples
        stats={actor:{field:round(median(obs["runs"][actor][field] for obs in samples[1:])/1e6,4)
                      for field in ("mech_ns","libdeflate_ns")} for actor in actors}
        print(name,stats,flush=True)
        (out/"observations.json").write_text(json.dumps({"actors":{role:sha256(path.read_bytes()).hexdigest()
                for role,path in (("archive",baseline),("candidate",candidate))}, "rows":rows},indent=2)+"\n")
    for child in actors.values():
        child.stdin.close()
        assert child.wait()==0
