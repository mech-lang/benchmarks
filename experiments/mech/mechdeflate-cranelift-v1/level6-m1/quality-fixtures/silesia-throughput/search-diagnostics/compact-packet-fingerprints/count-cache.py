"""Collect cached group counts from verified Silesia streams."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
import zlib

stage = Path(__file__).resolve().parent
corpus = Path(sys.argv[1])
manifest = (corpus/"corpus.json").read_bytes()
pinned = json.loads((stage/"packet-census.json").read_text())
assert sha256(manifest).hexdigest() == pinned["corpus_sha256"]
empty = stage/"empty-prefix"
assert empty.read_bytes() == b""
worker = stage/"cache-count/worker"
stats = ("materializations", "tagged_packets", "skipped_packets", "possible_positions")
records = {}
totals = Counter()
for name, case in json.loads(manifest)["files"].items():
    data = (corpus/name).read_bytes()
    assert sha256(data).hexdigest() == case["sha256"]
    result = run([worker, corpus/name, empty, "0", "--verify"], check=True, capture_output=True)
    assert zlib.decompress(result.stdout, -15) == data
    assert sha256(result.stdout).hexdigest() == pinned["files"][name]["stream_sha256"]
    rows = [line.split()[1:] for line in result.stderr.decode().splitlines() if line.startswith("packet-cache ")]
    assert len(rows) == 1
    record = dict(zip(stats, map(int, rows[0]), strict=True))
    assert record["tagged_packets"] >= max(record["materializations"], record["skipped_packets"])
    assert 4*(record["tagged_packets"]-record["skipped_packets"]) >= record["possible_positions"]
    records[name] = record
    totals.update(record)
write = {"corpus_sha256": pinned["corpus_sha256"], "worker_sha256": sha256(worker.read_bytes()).hexdigest(),
         "files": records, "total": totals}
(stage/"cache-counts.json").write_text(json.dumps(write, indent=2)+"\n")
print(json.dumps(totals, indent=2))
