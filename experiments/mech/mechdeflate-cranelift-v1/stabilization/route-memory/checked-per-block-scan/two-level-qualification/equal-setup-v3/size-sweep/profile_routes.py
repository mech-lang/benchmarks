"""Sample the reused contexts on the two specified mid-file segments."""
import collections
import csv
import json
from pathlib import Path
import struct
import subprocess
import sys
from routes import inputs, require, sha

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "call-profiles"))
from profile_run import symbols


def run(binary, ledger, corpus, output):
    pin = json.loads((HERE.parent / "call-profiles/baseline.json").read_bytes())
    require(sha(binary.read_bytes()) == pin["profile"], "profiler")
    lookup = symbols(binary)
    output.mkdir()
    cases = [(r, src) for r, src in inputs(ledger, corpus)
             if len(src) == 65536 and r["case"] in ("mr", "x-ray")]
    require(len(cases) == 2, "missing input")
    with (output / "symbols.csv").open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case", "actor", "samples", "symbol"])
        for r, src in cases:
            require(r["prefix_bytes"] == "0", "nonempty prefix")
            packet = struct.pack("<8I", len(src), 0, int(r["capacity"]), 6, 0, 0, 4, 1) + src
            for role, actor in [(0, "mech"), (2, "libdeflate")]:
                raw = output / f"{r['case']}-{actor}.txt"
                with raw.open("xb") as stream:
                    subprocess.run([binary, str(role), "12000"], input=packet, stdout=stream, check=True)
                lines = raw.read_text().splitlines()
                observed = int(lines[2].split()[1])
                require(len(lines) == 3 + observed and 12000 <= observed <= 40000, "sample count")
                require(lines[0] == lines[1] and len(lines[0].split()[2]) == 64, "unstable output")
                for symbol, n in collections.Counter(map(lookup, lines[3:])).most_common():
                    w.writerow([r["case"], actor, n, symbol])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
