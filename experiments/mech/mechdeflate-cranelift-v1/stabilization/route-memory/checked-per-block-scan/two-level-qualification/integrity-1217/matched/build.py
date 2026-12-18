"""Link the uninstrumented measured consumer with a named, independently pinned archive."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import json

HERE = Path(__file__).resolve().parent
PINS = {
    "encoder.o":"fd35728446cd309af78c9334d8af6539810f099b8e764bc769b852980441f726",
    "libdeflate-alloc.o":"d54cc202e299bcd92c533638846c979348dc9a5b947c95f150d31434e9ba232d",
    "libdeflate-arm.o":"1294dffb8fc3dcde0298edcb15c2314e630c17cdb9f7f1b7de1790cb27aaa7ad",
    "libdeflate.h":"1bb50a3ff8c6980c1031c0e9bb324cf99df51379fdca77a358644cca841765cc",
}


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def link(package, pin, peer, dest):
    dest.mkdir()
    archive=package/"lib/libmechdeflate.a"
    header=package/"include/mechdeflate.h"
    source=HERE/"paired.c"
    manifest=package/"manifest.json"
    meta=json.loads(manifest.read_bytes())
    if sha(archive)!=pin or meta["archive_sha256"]!=pin:
        raise ValueError("archive mismatch")
    for path,expected in meta["files_sha256"].items():
        rel=Path(path)
        if rel.is_absolute() or ".." in rel.parts or sha(package/rel)!=expected:
            raise ValueError("bad package member "+path)
    if any(sha(peer/k)!=digest for k,digest in PINS.items()):
        raise ValueError("wrong libdeflate objects or header")
    entry=dest/"paired"
    layout=dest/"link.map"
    objects=[peer/k for k in PINS if k.endswith(".o")]
    inputs=[source,header,manifest,archive,*objects,peer/"libdeflate.h"]
    before={str(p):sha(p) for p in inputs}
    cmd=["cc","-std=c11","-Wall","-Wextra","-Werror","-O2","-I"+str(package/"include"),
         "-I"+str(peer),str(source),*map(str,objects),str(archive),"-liconv","-lresolv",
         "-lz","-pthread","-Wl,-map,"+str(layout),"-o",str(entry)]
    with (dest/"link.log").open("xb") as log:
        subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
    if any(sha(p)!=before[str(p)] for p in inputs):
        raise ValueError("changed link input")
    text=layout.read_bytes()
    if any(bytes(path) not in text for path in [archive,*objects]):
        raise ValueError("wrong linkage")
    record=dict(command=cmd,inputs=before,worker=sha(entry),size=entry.stat().st_size,
                archive=pin,map=sha(layout),compiler=subprocess.check_output(["cc","--version"],text=True))
    (dest/"identity.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
    print(record["archive"],record["worker"],sha(dest/"identity.json"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("package",type=Path)
    p.add_argument("pin")
    p.add_argument("peer",type=Path)
    p.add_argument("dest",type=Path)
    a=p.parse_args()
    link(a.package.resolve(),a.pin,a.peer.resolve(),a.dest.resolve())
