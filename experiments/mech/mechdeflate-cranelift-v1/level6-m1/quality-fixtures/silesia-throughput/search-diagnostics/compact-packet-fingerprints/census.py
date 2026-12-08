"""Verify the counted streams against pinned libdeflate and sum the coverage."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
import zlib

stage = Path(__file__).resolve().parent
corpus = Path(sys.argv[1]).resolve()
empty = stage/"empty-prefix"
empty.write_bytes(b"")
manifest = (corpus/"corpus.json").read_bytes()
fingerprint = sha256(manifest).hexdigest()
assert fingerprint == "43a4bd756c15eb336f7adba9d0b3a3764efbc8d3cd6ab91d505f3827a03aad67"
lab = stage.parent.parent
names = ("indexed", "indexed_dense_10", "indexed_dense_11", "suffix_visits", "miss_nibble",
         "miss_five", "miss_byte", "full_packets", "dense_10", "dense_11", "skip_10_five",
         "skip_11_nibble", "skip_exact")
counted = {}
total = Counter()
for name, metadata in json.loads(manifest)["files"].items():
    source = corpus/name
    original = source.read_bytes()
    assert len(original) == metadata["bytes"] and sha256(original).hexdigest() == metadata["sha256"]
    arguments = [source, empty, "0", "--verify"]
    measured = run([stage/"census/worker", *arguments], capture_output=True, check=True)
    reference = run([lab/"libdeflate", *arguments], capture_output=True, check=True).stdout
    assert measured.stdout == reference and zlib.decompress(measured.stdout, -15) == original
    records = [line.split()[1:] for line in measured.stderr.decode().splitlines()
               if line.startswith("packet-census ")]
    assert len(records) == 1, measured.stderr
    data = dict(zip(names, map(int, records[0]), strict=True))
    assert data["indexed"] >= data["indexed_dense_11"] >= data["indexed_dense_10"]
    assert data["suffix_visits"] >= data["miss_byte"] >= data["miss_five"] >= data["miss_nibble"]
    assert data["full_packets"] >= data["dense_11"] >= data["dense_10"]
    assert data["skip_exact"] >= max(data["skip_10_five"], data["skip_11_nibble"])
    counted[name] = {"counts": data, "compressed_bytes": len(reference), "stream_sha256": sha256(reference).hexdigest()}
    total.update(data)
    print(name, data["suffix_visits"], data["full_packets"], data["skip_10_five"], data["skip_11_nibble"], flush=True)
assert sum(data["compressed_bytes"] for data in counted.values()) == 67_509_984
result = {"corpus_sha256": fingerprint, "total": total, "files": counted}
(stage/"packet-census.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(total, indent=2))
