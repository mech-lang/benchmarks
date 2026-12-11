from pathlib import Path
import hashlib
import json
import subprocess
import sys
import zlib

root = Path(__file__).parent
corpus = Path(sys.argv[1])
out = root / "prepared-packets-whole-group"
actors = {
    "subrange": root / "prepared-packets-subrange" / "driver",
    "whole": out / "driver",
}
references = json.loads((corpus.parent / "verified.json").read_text())["silesia"]
children = {
    name: subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for name, exe in actors.items()
}

def observe(child, path, order):
    child.stdin.write(f"{order} {path}\n".encode())
    child.stdin.flush()
    serial, grouped, peer, size, calls, hits, tokens = map(int, child.stdout.readline().split())
    data = child.stdout.read(size)
    check = references[path.name]["mech"]
    assert size == check["bytes"], (path, size, check)
    assert hashlib.sha256(data).hexdigest() == check["sha256"], path
    assert zlib.decompress(data, wbits=-15) == path.read_bytes(), path
    return dict(order=order, serial_ns=serial, grouped_ns=grouped, libdeflate_ns=peer,
                calls=calls, hits=hits, tokens=tokens, bytes=size, sha256=check["sha256"], inflated=True)

try:
    rows = {}
    cases = sys.argv[2:] or sorted(references)
    for i, case in enumerate(cases):
        roles = list(actors)
        if i % 2:
            roles.reverse()
        order = ("gcs", "csg", "sgc")[i % 3]
        rows[case] = {name: observe(children[name], corpus / case, order) for name in roles}
        print(case, [(name, round(row["grouped_ns"] / 1e6, 3),
                      round(row["libdeflate_ns"] / 1e6, 3))
                     for name, row in rows[case].items()], flush=True)
    (out / "observations.json").write_text(json.dumps(rows, indent=2) + "\n")
finally:
    for child in children.values():
        child.stdin.close()
        assert child.wait() == 0
