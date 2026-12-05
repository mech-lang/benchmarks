"""Hash the three emitted artifacts for each witness and each program form."""
import hashlib
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
names = (
    f"{program}/{form}/{artifact}"
    for program in ("generality", "pinned")
    for form in ("bytecode", "source")
    for artifact in ("program.mbc", "program.o", "report.json")
)
print(json.dumps({
    name: hashlib.sha256((root / name).read_bytes()).hexdigest()
    for name in names
}, indent=2))
