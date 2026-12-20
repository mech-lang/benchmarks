"""Untimed allocation census. Link the checked objects against the tracing runtime."""
import csv
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import build
import qualify as q


def link(peer, objects, runtime, allocator, manifest, out):
    source = q.MATCHED / "paired.c"
    archive = json.loads(manifest.read_bytes())
    units = [objects / "program.o", objects / "entry_6.o", allocator, objects / "lib.rs"]
    header = objects / "mechdeflate.h"
    shared = [peer / name for name in build.PINS if name.endswith(".o")]
    for unit in units:
        q.require(archive["inputs"][unit.name] == q.sha(unit), str(unit))
    q.require(archive["files_sha256"]["include/mechdeflate.h"] == q.sha(header), "header")
    for path, digest in build.PINS.items():
        q.require(q.sha(peer / path) == digest, path)
    binary = runtime / ("tracing-" + out.name)
    q.require(not binary.exists() and not out.exists(), "choose a fresh output")
    cmd = ["cc", "-O2", "-std=c11", "-I" + str(peer), "-I" + str(objects),
           str(source), *map(str, shared), str(objects / "program.o"),
           str(objects / "entry_6.o"), str(runtime / "libhost.a"), str(allocator),
           "-liconv", "-lresolv", "-lz", "-pthread", "-o", str(binary)]
    subprocess.run(cmd, check=True)
    out.mkdir()
    inputs = [*units, header, source, runtime / "libmech_gpu.rlib", runtime / "libhost.a",
              binary, *shared]
    hashes = {p.name: q.sha(p) for p in inputs}
    (out / "identity.json").write_text(json.dumps(hashes, sort_keys=True, indent=2) + "\n")
    return binary


def measure(binary, stage, files, record, out):
    name = record["case"]
    data = q.packet(record, stage, files)
    # The matched emit consumer reads four extra words instead of the
    # alternate length, round count and call count in the v3 packet.
    packet = data[:16] + struct.pack("<4I", 0, 0, 4, 0) + data[28:]
    p = subprocess.run([binary, "emit", "0" * 64], input=packet, capture_output=True, check=True)
    n, capacity = struct.unpack("<QQ", p.stdout[:16])
    prefix, = struct.unpack("<I", data[4:8])
    digest = hashlib.sha256(p.stdout[16 + prefix:]).hexdigest()
    q.require(len(p.stdout) == 16 + n and capacity >= n and digest == record["mech_sha"]
              and n - prefix == int(record["mech_bytes"]), name)
    (out / f"{record['level']}-{name}.txt").write_bytes(p.stderr)
    rows = [line.split() for line in p.stderr.decode().splitlines()]
    allocs = [s for s in rows if s[0] == "alloc"]
    counts = [sum(s[0] == tag for s in rows) for tag in ("phase", "replay", "sort")]
    return [record["level"], name, len(allocs), sum(int(s[4]) for s in allocs),
            sum(int(s[4]) for s in allocs if s[6] == "true"),
            sum(int(s[4]) for s in allocs if s[7] == "true"),
            sum(int(s[1]) for s in rows if s[0] == "transform"), *counts, digest]


def run(root, stage, peer, objects, runtime, allocator, manifest, out):
    q.require(root.resolve() == ROOT, "unexpected protocol location")
    binary = link(peer, objects, runtime, allocator, manifest, out)
    files = {r["name"]: r for r in json.loads((stage / "fixtures.json").read_bytes())}
    records = [r for r in q.inventory() if r["group"] == "fixtures"]
    q.require(len(records) == 162, "fixture coverage")
    with (out / "summary.csv").open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["level", "case", "allocations", "bytes", "zero_requested", "zero_mapped",
                    "transform_bytes", "phase_calls", "replays", "sort_requests", "mech_sha"])
        for record in records:
            w.writerow(measure(binary, stage, files, record, out))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
