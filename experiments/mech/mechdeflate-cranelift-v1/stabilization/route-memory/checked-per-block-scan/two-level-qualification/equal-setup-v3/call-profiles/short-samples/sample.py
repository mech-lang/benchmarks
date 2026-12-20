"""Link or sample the fixed main-thread diagnostic on check18."""
import collections
import csv
import json
import struct
import subprocess
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
import build
from profile_run import symbols
import qualify as q

CASES = [(level, name) for level in (6, 12)
         for name in ("empty", "one-stored", "seven-stored-prefix")]
CASES += [(6, name) for name in ("eight-literals", "eight-overlap", "eight-literals-prefix")]
SAMPLES = 12000


def link(binary, package, peer):
    trial = HERE.parent / "fixture-check/check18"
    full = json.loads((trial / "pin.json").read_bytes())["v3"]
    q.require((package / "manifest.json").read_bytes() == (trial / "manifest.json").read_bytes(),
              "package")
    archive = package / "lib/libmechdeflate.a"
    q.require(q.sha(archive) == full["archive"], "archive")
    for path, digest in json.loads((package / "manifest.json").read_bytes())["files_sha256"].items():
        q.require(q.sha(package / path) == digest, "member")
    for path, digest in build.PINS.items():
        q.require(q.sha(peer / path) == digest, path)
    objects = [peer / path for path in build.PINS if path.endswith(".o")]
    driver = q.MATCHED / "profile.c"
    command = ["cc", "-std=c11", "-O2", "-I" + str(package / "include"), "-I" + str(peer),
               str(driver), *map(str, objects), str(archive), "-liconv", "-lresolv", "-lz",
               "-pthread", "-o", str(binary)]
    q.require(not binary.exists(), "choose a new binary")
    # Amortize the clock and avoid sampling only the first instructions
    # after a time read. The shared batch still creates and releases each
    # result, and its accumulated output count must match all 512 calls.
    src = driver.read_text()
    for before, after in [
        ("cap,1,0);", "cap,512,0);"),
        ("bytes!=received", "512*bytes!=received"),
        ("++calls;", "calls+=512;"),
    ]:
        q.require(src.count(before) == 1, before)
        src = src.replace(before, after)
    with tempfile.TemporaryDirectory() as tmp:
        local = Path(tmp) / "batched.c"
        local.write_text(src)
        command[command.index(str(driver))] = str(local)
        command.insert(3, "-I" + str(q.MATCHED))
        subprocess.run(command, check=True)
        driver_digest = q.sha(local)
    sources = [driver, q.MATCHED / "paired.c", HERE / "sample.py", HERE.parent / "profile_run.py"]
    receipt = dict(batched_source=driver_digest, command=command, binary=q.sha(binary), sources={x.name: q.sha(x) for x in sources},
                   candidate=full, peer=build.PINS)
    with (HERE / "pin.json").open("x") as f:
        json.dump(receipt, f, indent=2, sort_keys=True)
        print(file=f)


def collect(binary, stage, out):
    pin = json.loads((HERE / "pin.json").read_bytes())
    q.require(q.sha(binary) == pin["binary"], "profile binary")
    for x in (HERE / "sample.py", HERE.parent / "profile_run.py", q.MATCHED / "profile.c",
              q.MATCHED / "paired.c"):
        q.require(q.sha(x) == pin["sources"][x.name], "changed " + x.name)
    lookup = symbols(binary)
    records = {(r["level"], r["case"]): r for r in q.inventory()}
    files = {f["name"]: f for f in json.loads((stage / "fixtures.json").read_bytes())}
    out.mkdir()
    with (out / "symbols.csv").open("x") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["level", "case", "samples", "symbol"])
        for level, name in CASES:
            record = records[level, name]
            data = q.packet(record, stage, files)
            packet = data[:16] + struct.pack("<4I", 0, 0, 4, 1) + data[28:]
            path = out / f"{level}-{name}.txt"
            with path.open("xb") as raw:
                subprocess.run([binary, "0", str(SAMPLES)], input=packet, stdout=raw, check=True)
            lines = path.read_text().splitlines()
            for result in lines[:2]:
                q.require(result.split()[1:] == [record["mech_bytes"], record["mech_sha"]], "output")
            q.require(len(lines) == SAMPLES + 3 and int(lines[2].split()[1]) == SAMPLES, "samples")
            counts = collections.Counter(map(lookup, lines[3:]))
            for symbol, count in counts.most_common():
                writer.writerow([level, name, count, symbol])
            print(level, name, counts.most_common(1), flush=True)


if __name__ == "__main__":
    {"link": link, "collect": collect}[sys.argv[1]](*map(Path, sys.argv[2:]))
