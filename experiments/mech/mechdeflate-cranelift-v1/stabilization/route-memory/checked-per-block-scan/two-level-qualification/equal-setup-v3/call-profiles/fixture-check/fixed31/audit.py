"""Verify independent build identities and count changes in the previously sampled functions."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PEER = ROOT / "history-workers/proof-28"


def read(p):
    return json.loads(p.read_bytes())


def verify():
    base = read(PEER / "28-manifest.json")
    old = read(ROOT / "native28.json")
    hashes = []
    for label in ("check31", "check31-pair"):
        trial = HERE.parent / label
        manifest = read(trial / "manifest.json")
        pin = read(trial / "pin.json")["v3"]
        assert hashlib.sha256((trial / "identity.json").read_bytes()).hexdigest() == pin["identity"]
        assert pin["worker"] == read(trial / "identity.json")["worker"]
        assert pin["archive"] == manifest["archive_sha256"]
        assert pin["compiler"] == manifest["compiler_sha256"] == (trial / "compiler.sha256").read_text().split()[0]
        assert manifest["inputs"].keys() == base["inputs"].keys()
        assert {k for k, v in base["inputs"].items() if manifest["inputs"][k] != v} == {"entry_6.o"}
        assert manifest["files_sha256"]["include/mechdeflate.h"] == base["files_sha256"]["include/mechdeflate.h"]
        for k in ("cc", "machine", "os", "protocol", "rust", "sources", "shared"):
            assert pin[k] == old[k], k
        hashes.append(manifest["inputs"]["entry_6.o"])
        with gzip.open(trial / "emit.log.gz", "rt") as f:
            guards = dict(re.findall(r"compact-stage: (\w+) guarded lengths (.+)", f.read()))
        with (trial / "counts.csv").open() as f:
            stats = {row["symbol"].lstrip("_"): row for row in csv.DictReader(f)}
        for name, requirements in guards.items():
            row = stats[name]
            print(label, name, requirements, "conditional branches",
                  row["before_conditional_branches"], row["after_conditional_branches"])
        assert guards
        if label == "check31":
            first = guards
        else:
            assert guards == first
    assert len(set(hashes)) == len(hashes)
    for name, previous in (("checked-default-31", "checked-default-17b"), ("objects-31", "objects-17b")):
        control = read(PEER / ("default28-manifest.json" if name.startswith("checked") else "28-manifest.json"))
        for leaf in ("program.o", "entry_6.o", "mechdeflate.h", "src/lib.rs"):
            digest = (control["files_sha256"]["include/mechdeflate.h"] if leaf == "mechdeflate.h"
                      else control["inputs"][Path(leaf).name])
            assert f"{digest} {previous}/{leaf} {name}/{leaf}" in (HERE / "identity.log").read_text()
    assert (HERE.parent / "check31/change.patch").read_bytes() == (HERE.parent / "check31-pair/change.patch").read_bytes()
    print("Both configurations match all reference linked inputs except the Level 6 object.")
    print("Default and original tuned compilation reproduce both object hashes, header and wrapper.")


if __name__ == "__main__":
    verify()
