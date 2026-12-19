"""Derive branch witnesses on the pinned mid-file size sweep without modifying either encoder."""
import csv
import hashlib
from pathlib import Path
import sys

LEDGER = "895eb613bb3bf077bfcef76a987d36c25290615b77c72bef848abee73186aa2d"
PIN = {"level6.mec": "67ec33e38c9284abc116ee69a4e694d044f65d2b2bff5c83ec6cf5fc3503e214",
       "mechdeflate.mec": "cb4abc065bbf92ee85cea4a4852e7531452ff265619e0e01b3e3aab2b7b995e8"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def witness(src):
    n = len(src)
    require(n >= 65536, "short or sparse screen could apply")
    first = len(set(src[:512]))
    require(1 < first < 208, "repetition or stored screen unresolved")
    # A legal period is at most 64. A conflicting byte suffices to refute it.
    require(all(src[:512] != src[p:p + 512] for p in range(2, 65)), "period unresolved")
    # The first grid boundary eligible for a stored island lies between
    # 8192 and 65535 inclusive, and must pass a 208-symbol screen.
    interior = max(len(set(src[i:i + 512])) for i in range(8192, 65536, 8192))
    require(interior < 208, "island unresolved")
    tallies = all(src[i] != src[i + 1] for i in (0, 2, 4))
    if n > 1048576:
        route, reason = "reference", "length"
    elif first >= 80:
        route, reason = "reference", "broad"
    elif n <= 65538 and tallies:
        route, reason = "medium", "halfword"
    else:
        route, reason = "indexed", "index"
    return first, interior, int(tallies), route, reason


def inputs(ledger, corpus):
    require(sha(ledger.read_bytes()) == LEDGER, "wrong qualification ledger")
    with ledger.open() as f:
        cases = [r for r in csv.DictReader(f) if (r["level"], r["study"], r["policy"])
                 == ("6", "size", "reuse")]
    require(len(cases) == len({(r["case"], r["input_bytes"]) for r in cases}) == 120, "inventory")
    for r in cases:
        source = corpus / r["case"]
        with source.open("rb") as f:
            f.seek(source.stat().st_size // 2 - 65536)
            src = f.read(int(r["input_bytes"]))
        require(len(src) == int(r["input_bytes"]) and sha(src) == r["input_sha256"], "input digest")
        yield r, src


def collect(library, ledger, corpus, output):
    for name, pin in PIN.items():
        require(sha((library / name).read_bytes()) == pin, name)
    with output.open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case", "bytes", "sha256", "initial_distinct", "max_island_distinct",
                    "three_unequal_pairs", "route", "reason", "historical_B_ratio"])
        for r, src in inputs(ledger, corpus):
            w.writerow([r["case"], len(src), sha(src), *witness(src), r["B_ratio"]])


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
