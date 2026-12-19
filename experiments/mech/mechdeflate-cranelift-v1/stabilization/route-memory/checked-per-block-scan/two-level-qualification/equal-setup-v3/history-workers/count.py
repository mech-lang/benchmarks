"""Count separate publications and pin attempts. Never time an instrumented process."""
from pathlib import Path
import csv
import hashlib
import json
import struct
import subprocess
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qualify as q


def measure(executable, corpus, folder):
    folder.mkdir()
    cases = [r for r in q.inventory() if r["group"] == "silesia" and r["level"] == 6]
    q.require(len(cases) == 12, "wrong number of files")
    names = "prepared failed unavailable_pins accepted rejected both rejection_pins".split()
    with (folder/"counts.csv").open("x") as out, (folder/"raw.txt").open("xb") as log:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["case", "replicate", *names, "rejected_only", "never_pinned", "output_sha256"])
        for replicate in range(3):
            for row in cases:
                data = (corpus/row["case"]).read_bytes()
                q.require(hashlib.sha256(data).hexdigest() == row["source"] and
                          int(row["prefix_bytes"]) == 0, "wrong source")
                payload = struct.pack("<II", len(data), int(row["capacity"])) + data
                r = subprocess.run([executable], input=payload, capture_output=True)
                log.write(f'{replicate} {row["case"]}\n'.encode() + r.stderr)
                r.check_returncode()
                digest = hashlib.sha256(r.stdout).hexdigest()
                q.require(digest == row["mech_sha"] and zlib.decompress(r.stdout, -15) == data,
                          "output mismatch")
                totals = [0] * len(names)
                for line in r.stderr.decode().splitlines():
                    q.require(line.startswith("page_counts "), "unexpected diagnostic")
                    sample = json.loads(line.removeprefix("page_counts "))
                    q.require(len(sample) == len(names) and all(type(x) is int and x >= 0 for x in sample),
                              "invalid counters")
                    totals = [a + b for a, b in zip(totals, sample)]
                ready, _, _, yes, no, both, attempts = totals
                untouched = ready - yes - no + both
                q.require(min(yes, no) >= both and untouched >= 0 and attempts >= no, "counter inconsistency")
                w.writerow([row["case"], replicate, *totals, no - both, untouched, digest])
                out.flush()


if __name__ == "__main__":
    measure(*map(Path, sys.argv[1:]))
