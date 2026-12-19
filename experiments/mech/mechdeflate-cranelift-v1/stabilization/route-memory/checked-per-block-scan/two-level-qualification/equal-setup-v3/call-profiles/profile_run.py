"""python3 -B profile_run.py PROFILE_BINARY FIXTURE_STAGE NEW_DIRECTORY"""
import bisect
import collections
import csv
import json
from pathlib import Path
import struct
import subprocess
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import qualify as q

def symbols(binary):
    addresses, names = [], []
    with subprocess.Popen(["nm", "-n", binary], stdout=subprocess.PIPE, text=True) as proc:
        for line in proc.stdout:
            parts = line.split()
            if len(parts) == 3 and parts[1] in ("t","T"):
                addresses.append(int(parts[0],16))
                names.append(parts[2])
    q.require(proc.returncode == 0 and addresses == sorted(addresses), "symbol table")
    def lookup(pc):
        try:
            offset = int(pc,16)
        except ValueError:
            return pc
        n = bisect.bisect_right(addresses,offset)
        return names[n-1] if n else "unresolved"
    return lookup

def collect(binary, stage, out):
    pin = json.loads((HERE/"baseline.json").read_bytes())
    q.require(q.sha(binary) == pin["profile"], "profile identity")
    for name, digest in pin["sources"].items():
        q.require(q.sha(q.MATCHED/name) == digest, "source identity")
    lookup = symbols(binary)
    cases = ["empty","seven-stored-prefix","eight-literals","128-biased-dynamic",
             "reymont-prefix-1024","prefix-periodic-1024"]
    rows = {(r["level"],r["case"]):r for r in q.inventory()}
    files = {f["name"]: f for f in json.loads((stage/"fixtures.json").read_bytes())}
    out.mkdir()
    with (out/"symbols.csv").open("x") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(["level","case","samples","symbol"])
        for lv in [6,12]:
            for name in cases:
                r = rows[lv,name]
                data = q.packet(r,stage,files)
                packet = data[:16]+struct.pack("<4I",0,0,4,1)+data[28:]
                with (out/f"{lv}-{name}.txt").open("xb") as raw:
                    subprocess.run([binary,"0","6000"],input=packet,stdout=raw,check=True)
                lines = (out/f"{lv}-{name}.txt").read_text().splitlines()
                for result in lines[:2]:
                    q.require(result.split()[1:] == [r["mech_bytes"],r["mech_sha"]],"output")
                q.require(len(lines) == 6003 and lines[2].split()[1] == "6000","samples")
                counts = collections.Counter(map(lookup,lines[3:]))
                for symbol,n in counts.most_common():
                    w.writerow([lv,name,n,symbol])

if __name__ == "__main__":
    collect(*map(Path,sys.argv[1:]))
