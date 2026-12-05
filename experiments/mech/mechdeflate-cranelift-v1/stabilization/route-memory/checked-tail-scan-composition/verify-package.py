"""Verify the relocated archive against its manifest and independent fixture."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

package = Path(sys.argv[1])
manifest = json.loads((package / "manifest.json").read_text())
assert manifest["schema"] == "mech.compact-library-package.v1"
assert manifest["library"] == "multiple_tails"
module = manifest["module"]
assert module["transport_version"] == 2
assert module["contract_version"] == module["work_policy"] == 8
assert manifest["runtime"]["inline_owner_records"] == 12

def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()

for name, expected in sorted(manifest["files_sha256"].items()):
    actual = digest(package / name)
    assert actual == expected, name
    print(f"{actual}  {name}")
source = package / manifest["sources"]["program"]
assert source.stat().st_size == 325
assert digest(source) == "d6e8ee6f88c7af2b5c0fba62d4a0e6c1f10ff5aed2ffee1e7e896b811313575b"
limits = package / "native-compile-limits.json"
assert digest(limits) == digest(Path(sys.argv[2]))
if len(sys.argv) > 3:
    assert manifest["compiler_sha256"] == digest(Path(sys.argv[3]))
archive = package / "lib/libmultiple_tails.a"
program = subprocess.check_output(["ar", "-p", archive, "program.o"])
assert hashlib.sha256(program).hexdigest() == module["sha256"]
print(f'{module["sha256"]}  lib/libmultiple_tails.a:program.o')
print("work", subprocess.check_output(
    [sys.executable, Path(__file__).with_name("receipt-work.py"), package], text=True
).strip())
