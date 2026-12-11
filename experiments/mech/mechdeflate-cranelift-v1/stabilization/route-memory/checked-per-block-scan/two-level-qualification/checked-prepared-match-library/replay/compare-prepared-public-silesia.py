from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import zlib

refs, released, candidate, output = map(Path, sys.argv[1:])
corpus = refs / "silesia"
pins = json.loads((corpus / "corpus.json").read_text())["files"]
frozen = json.loads((refs / "level6/verified.json").read_text())["silesia"]
prefix = refs / "level6/silesia/empty-prefix"
assert prefix.stat().st_size == 0
drivers = {"released": released, "prepared": candidate}
process = {role: subprocess.Popen([str(path), "6"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
           for role, path in drivers.items()}

def digest(data):
    return sha256(data).hexdigest()

def observe(child, name, first, expected):
    child.stdin.write(f"{corpus / name} {prefix} 0 {first}\n".encode())
    child.stdin.flush()
    elapsed_mech, elapsed_c, mech_len, c_len, cpu_mech, cpu_c = map(int, child.stdout.readline().split())
    streams = [child.stdout.read(mech_len), child.stdout.read(c_len)]
    records = {}
    for role, raw, elapsed, cpu in zip(
        ["mech", "libdeflate"], streams, [elapsed_mech, elapsed_c], [cpu_mech, cpu_c], strict=True,
    ):
        verify = {"bytes": len(raw), "sha256": digest(raw)}
        assert verify == frozen[name][role], (name, role, verify, frozen[name][role])
        inflater = zlib.decompressobj(-15)
        assert inflater.decompress(raw) + inflater.flush() == expected
        assert inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail
        records[role] = dict(ns=elapsed, thread_cpu_ns=cpu, inflated=True, **verify)
    return records

rows = {}
try:
    for i, (name, pin) in enumerate(pins.items()):
        expected = (corpus / name).read_bytes()
        assert digest(expected) == pin["sha256"]
        order = list(drivers)
        if i % 2:
            order.reverse()
        first = (i // 2) % 2
        observations = {role: observe(process[role], name, first, expected) for role in order}
        rows[name] = dict(order=order, first="libdeflate" if first else "mech", **observations)
        print(name, {k: tuple(round(row[actor]["ns"] / 1e6, 3) for actor in ("mech", "libdeflate"))
                     for k, row in observations.items()}, flush=True)
    totals = {}
    for role in drivers:
        m = sum(row[role]["mech"]["ns"] for row in rows.values())
        c = sum(row[role]["libdeflate"]["ns"] for row in rows.values())
        totals[role] = dict(mech_ns=m, libdeflate_ns=c, ratio=m/c,
                            wins=sum(row[role]["mech"]["ns"] < row[role]["libdeflate"]["ns"] for row in rows.values()))
    print(totals, flush=True)
    output.write_text(json.dumps(dict(drivers={r:digest(p.read_bytes()) for r,p in drivers.items()},
                                      rows=rows, totals=totals), indent=2) + "\n")
finally:
    for child in process.values():
        child.stdin.close()
        assert child.wait() == 0
