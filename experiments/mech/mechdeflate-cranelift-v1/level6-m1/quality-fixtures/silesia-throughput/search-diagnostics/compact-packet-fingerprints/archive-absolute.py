"""Preserve the independent absolute-packet comparison."""
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
import tarfile

stage = Path(__file__).resolve().parent
bench = stage.parents[2]/(
    "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/"
    "quality-fixtures/silesia-throughput/search-diagnostics/compact-packet-fingerprints"
)
verified = json.loads((stage/"verified-absolute-cache.json").read_text())
assert len(verified["silesia"]) == 12 and len(verified["fixtures"]) == 81
for record in verified["fixtures"].values():
    assert record["absolute-cache"] == record["libdeflate"]
for record in verified["silesia"].values():
    assert record["streams"]["absolute-cache"] == record["streams"]["libdeflate"]
screen = run_path(str(stage/"archive.py"))["screen"]
raw, totals = screen(stage, "absolute-cache", verified, "four-predecessors")
(bench/"absolute-summary.json").write_text(json.dumps(totals, indent=2)+"\n")
with gzip.open(bench/"absolute-observations.json.gz","wt",compresslevel=1) as output:
    json.dump({"screen": raw, "verification": verified}, output)
with tarfile.open(bench/"absolute-sources.tar.gz","w:gz",compresslevel=1) as output:
    for entry in ("build-absolute.py", "build-c.py", "absolute-cache.h", "archive-absolute.py",
                  "absolute-cache/matchfinder.patch", "absolute-cache/build-pins.json"):
        output.add(stage/entry, arcname=entry)
copy2(stage/"archive-absolute.py", bench/"archive-absolute.py")
print(json.dumps(totals["seconds"],indent=2))
