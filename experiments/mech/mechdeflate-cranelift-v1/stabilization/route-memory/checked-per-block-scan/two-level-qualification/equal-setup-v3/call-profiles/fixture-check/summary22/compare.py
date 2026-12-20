"""Replay all five pinned screens independently and report changes from both full baselines."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent.parent
FULL = HERE.parents[1] / "results"
TRIALS = ["relations", "choices", "relations+choices", "branch", "leaves"]


def read(ledger):
    with ledger.open() as f:
        rows = list(csv.DictReader(f))
    panel = {(r["level"], r["case"], r["policy"]): r for r in rows if r["group"]=="fixtures"}
    if len(panel) != 324:
        raise ValueError(ledger)
    return panel


def replay(label):
    path = HERE / label
    pin = json.loads((path / "pin.json").read_bytes())["v3"]
    manifest = json.loads((path / "manifest.json").read_bytes())
    if (manifest["archive_sha256"], manifest["compiler_sha256"]) != (pin["archive"], pin["compiler"]):
        raise ValueError(label)
    for section in ["libhost.a", "program.o", "lib.rs", "allocator.o", "libmech_gpu.rlib"]:
        reference = json.loads((HERE / "check17/manifest.json").read_bytes())["inputs"]
        if reference[section] != manifest["inputs"][section]:
            raise ValueError(section)
    with tempfile.TemporaryDirectory() as scratch:
        dest = Path(scratch)
        shutil.copyfile(path / "m1/raw.txt", dest / "raw.txt")
        cmd = [sys.executable, "-B", HERE / "check.py", "replay", path / "pin.json", "--output", dest]
        result = subprocess.run(cmd, stdout=subprocess.PIPE)
        if result.returncode not in (0, 1):
            raise ValueError(label)
        data = (dest / "ledger.csv").read_bytes()
        if data != (path / "m1/ledger.csv").read_bytes():
            raise ValueError("mismatched replay for " + label)
        return hashlib.sha256(data).hexdigest()


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["build", "L6_reuse", "L6_fresh", "L12_reuse", "L12_fresh", "gained", "lost",
                     "slower_mech", "slower_c", "replay_sha256"])
    ref = read(FULL / "m1-native17/ledger.csv")
    for name in ["default17", "tuned17"] + ["check22-" + trial for trial in TRIALS]:
        path = {"default17": FULL / "m1-nativedefault17", "tuned17": FULL / "m1-native17"}.get(name)
        digest = replay(name) if path is None else ""
        rows = read((path or HERE / name / "m1") / "ledger.csv")
        if ref.keys() != rows.keys():
            raise ValueError("different inventory")
        wins = [sum(r["pass"] == "True" for (l, _, p), r in rows.items() if l == level and p == policy)
                for level in ("6", "12") for policy in ("reuse", "fresh")]
        changes = [sum(r["pass"] == state and ref[k]["pass"] != state for k, r in rows.items())
                   for state in ("True", "False")]
        slower = [sum(float(r[field]) > float(ref[k][field]) for k, r in rows.items())
                  for field in ("mech_ns", "c_ns")]
        writer.writerow([name, *wins, *changes, *slower, digest])


if __name__ == "__main__":
    main()
