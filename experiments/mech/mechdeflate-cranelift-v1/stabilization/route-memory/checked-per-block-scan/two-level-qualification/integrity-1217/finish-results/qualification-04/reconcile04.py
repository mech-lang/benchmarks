"""Compare the two observed campaigns on the same rows. No cross-session adjustment."""
from pathlib import Path
import csv
import hashlib
import math
import sys

PREVIOUS = "b02be90dcb232b6057f3309b089c1c34437e717d08faff99eeed19fad67f455e"
KEYS = "index panel study case level input_bytes input_sha256 prefix_bytes prefix_sha256 capacity result_capacity policy".split()
VALUES = "B_mech_ns B_c_ns B_ratio B_lower B_upper B_mech_first B_c_first B_visit_one B_visit_two".split()


def index(path):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    by_input = {tuple(row[k] for k in KEYS): row for row in rows}
    if len(by_input) != len(rows) or len(rows) != 1238:
        raise ValueError("missing or repeated input")
    for row in rows:
        if any(not math.isfinite(float(row[k])) or float(row[k]) <= 0 for k in VALUES):
            raise ValueError("invalid measurement")
        if not math.isclose(float(row["B_mech_ns"])/float(row["B_c_ns"]),float(row["B_ratio"]),rel_tol=1e-12):
            raise ValueError("inconsistent ratio")
    return by_input


def comparison(previous, current, output):
    if hashlib.sha256(previous.read_bytes()).hexdigest() != PREVIOUS:
        raise ValueError("previous ledger pin")
    old, new = index(previous), index(current)
    if old.keys() != new.keys():
        raise ValueError("workload changed")
    with output.open("x",newline="") as stream:
        w = csv.writer(stream,lineterminator="\n")
        w.writerow(KEYS + [tag+k[2:] for tag in ("prior_","current_") for k in VALUES] +
                   ["mech_current_over_prior","libdeflate_current_over_prior","win_to_nonwin","nonwin_to_win"])
        for key, row in new.items():
            prev = old[key]
            before, after = (float(s["B_ratio"]) for s in (prev,row))
            w.writerow(list(key) + [s[k] for s in (prev,row) for k in VALUES] +
                       [float(row[k])/float(prev[k]) for k in ("B_mech_ns","B_c_ns")] +
                       [int(before < 1 <= after), int(after < 1 <= before)])


if __name__ == "__main__":
    comparison(*map(Path,sys.argv[1:]))
