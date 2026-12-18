"""Disposable dry run. Public seeds here must never be used for evaluation."""
from pathlib import Path
import tempfile

from holdout import derive, check, generator
from record_io import need,sha,canonical,read
from datasets import contrast

def reject(call):
    try:
        call()
    except ValueError:
        return
    raise ValueError("tamper succeeded")


def test(tmp):
    testfile=tmp/"data"
    testfile.mkdir()
    path=testfile/"artificial"
    path.write_bytes(bytes(range(256))*4102)
    seeds={k:sha(k.encode()) for k in ("draw6","draw12","extras")}
    seeds["contrast"]=[sha(str(i).encode()) for i in range(17)]
    seal=sha(b"only for unit tests")
    manifest=tmp/"review.json"
    spec=derive(testfile,seal,seeds)
    manifest.write_text(canonical(spec))
    pin=sha(read(manifest))
    rows=check(testfile,seal,manifest,pin)
    need(sum(1 for m,s,p in rows)==1032,"wrong total")
    reject(lambda:check(testfile,"1"*64,manifest,pin))
    spec["rows"][0]["prefix_sha256"]="0"*64
    manifest.write_text(canonical(spec))
    reject(lambda:check(testfile,seal,manifest,pin))
    reject(lambda:check(testfile,seal,manifest,sha(read(manifest))))
    manifest.write_text(canonical(derive(testfile,seal,seeds)))
    path.write_bytes(b"1"+read(path)[1:])
    reject(lambda:check(testfile,seal,manifest,pin))
    print("1,032 dry-run identities regenerated, 4 changes rejected")

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        test(Path(d))
