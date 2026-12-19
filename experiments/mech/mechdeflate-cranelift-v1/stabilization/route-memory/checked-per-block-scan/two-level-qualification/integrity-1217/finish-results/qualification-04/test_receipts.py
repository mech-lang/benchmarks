"""Negative controls on temporary copies only. Run after replay with its output path."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import runpy
import shutil
import sys

here = Path(__file__).parent
validate = runpy.run_path(str(here / "phase-results04.py"))["phase_results"]
compare = runpy.run_path(str(here / "reconcile04.py"))["comparison"]
root = Path(sys.argv[1])
source = root / "receipts-04"
verdict = json.loads((root / "first-verdict.json").read_bytes())


def reject(label, action):
    try:
        action()
    except (ValueError, FileNotFoundError):
        print("Rejected", label)
        return
    raise ValueError("accepted invalid " + label)


def update(directory, filename, value):
    (directory / filename).write_text(value)
    files = ("started", "ended", "phase", "stdout", "stderr", "exit")
    (directory / "control.sha256").write_text("".join(
        hashlib.sha256((directory / f).read_bytes()).hexdigest()+"  "+f+"\n" for f in files))


def edit(label, change):
    with TemporaryDirectory() as tmp:
        trial = Path(tmp) / "receipts"
        shutil.copytree(source,trial)
        change(trial)
        reject(label, lambda: validate(trial,verdict))


validate(source,verdict)
edit("absent phase",lambda d: (d/"performance").rename(d/"absent"))
edit("extra phase",lambda d: (d/"other").mkdir())
edit("modified output",lambda d: (d/"build"/"stdout").write_text("changed"))
edit("inconsistent exit",lambda d: update(d/"verify","exit","2\n"))
edit("swapped phase",lambda d: update(d/"build","phase","functional\n"))
edit("changed decision",lambda d: update(d/"verify-replay","stdout","Final verifier exit 0\n{}\n"))
edit("missing corruption test",lambda d: update(d/"tamper","stdout","unmodified 0 accepted {}\n"))
with TemporaryDirectory() as tmp:
    previous = root / "previous/ledger.csv"
    current = root / "known-account/ledger.csv"
    rows = current.read_bytes().splitlines(keepends=True)
    trial = Path(tmp) / "trial.csv"
    destination = Path(tmp) / "result.csv"
    reject("prior ledger swap",lambda: compare(current,current,destination))
    for label, wrong in [("incomplete set",rows[:-1]),("duplicate",rows[:-1]+rows[-2:-1]),
                          ("changed identity",rows[:1]+[b"99"+rows[1]]+rows[2:])]:
        trial.write_bytes(b"".join(wrong))
        reject(label,lambda: compare(previous,trial,destination))
validate(source,verdict)
print("All eleven controls rejected. Original phase records verified.")
