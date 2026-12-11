from hashlib import sha256
from pathlib import Path
import json
import os
import subprocess
import sys
import zlib

refs, output = map(Path, sys.argv[1:3])
level = int(sys.argv[3])
drivers = {name: Path(path) for name, path in (arg.split('=', 1) for arg in sys.argv[4:])}
assert level in (6,12) and len(drivers) >= 2
corpus = refs / "silesia"
pins = json.loads((corpus / "corpus.json").read_text())["files"]
frozen = json.loads((refs / "level6/verified.json").read_text())["silesia"] if level == 6 else {
    name: {"mech": row["F"], "libdeflate": row["libdeflate"]}
    for name, row in json.loads((refs / "level12-reference.json").read_text())["silesia_independent_inflation"].items()
}
prefix = refs / "level6/silesia/empty-prefix"
assert prefix.stat().st_size == 0
process = {role: subprocess.Popen([str(path), str(level)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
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
    selected = os.environ.get("MECH_COMPARE_FILES", "").split()
    names = selected or list(pins)
    for i, name in enumerate(names):
        pin = pins[name]
        expected = (corpus / name).read_bytes()
        assert digest(expected) == pin["sha256"]
        order = list(drivers)
        start = i % len(order)
        order = order[start:] + order[:start]
        if (i // len(order)) % 2:
            order.reverse()
        first = i % 2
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
