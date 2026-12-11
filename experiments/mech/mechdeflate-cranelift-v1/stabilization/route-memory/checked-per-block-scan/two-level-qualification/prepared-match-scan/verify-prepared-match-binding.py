from pathlib import Path
import hashlib
import json
import shlex
import subprocess
import sys
import time

root = Path(__file__).parent
folder = root / "bound-prepared-match-scan"
base = shlex.split((folder / "level6.command").read_text())
original = Path(base[2]).read_text()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def observation(directory):
    d = json.loads((directory / "report.json").read_text())
    proof = d["checked_admission_inventory"]["nested_byte_tables"]
    histories = proof.get("epoch_histories", {})
    scans = [row["prepared_scan"] for row in histories.values() if "prepared_scan" in row]
    return dict(proofs=scans, object_sha256=sha(directory / "diagnostic.o"),
                bytecode_sha256=sha(directory / "program.mbc"),
                effects=d["object_attempts"][0]["checked_resources"])

def check(name, altered=False):
    out = folder / name
    out.mkdir()
    args = base.copy()
    args[-2:] = [str(out), "source" if altered else "bytecode"]
    if altered:
        start = original.index("level6-reference-lazy-prepared(")
        end = original.index("\n\n", start)
        before = "count := observations + 1u64"
        after = "count := observations + 2u64"
        scoped = original[start:end]
        assert scoped.count(before) == 1
        changed = out / Path(args[2]).name
        changed.write_text(original[:start] + scoped.replace(before, after) + original[end:])
        args[2] = str(changed)
    (out / "command").write_text(shlex.join(args) + "\n")
    started = time.monotonic()
    with (out / "run.log").open("wb") as log:
        result = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT)
    print(name, result.returncode, round(time.monotonic() - started, 3), flush=True)
    if result.returncode:
        print((out / "run.log").read_text()[-3400:])
        sys.exit(result.returncode)
    return observation(out)

source = observation(folder / "level6")
assert len(source["proofs"]) == 1, source["proofs"]
assert source["proofs"][0]["port"] == 0
parent = json.loads(Path(sys.argv[1]).read_text())
assert source["object_sha256"] == parent["level6"]["object_sha256"]
assert source["bytecode_sha256"] == parent["level6"]["bytecode_sha256"]
print("Level 6 source", source["proofs"], flush=True)
decoded = check("decoded")
assert source == decoded
negative = check("changed-tally", altered=True)
assert not negative["proofs"]
assert negative["bytecode_sha256"] != source["bytecode_sha256"]
for rows in [source, decoded, negative]:
    del rows["effects"]
(folder / "scan-verification.json").write_text(json.dumps(
    {"source": source, "decoded": decoded, "changed-tally": negative}, indent=2
) + "\n")
print("Prepared scan source and bytecode agree. The changed tally declined the prepared scan.", flush=True)
