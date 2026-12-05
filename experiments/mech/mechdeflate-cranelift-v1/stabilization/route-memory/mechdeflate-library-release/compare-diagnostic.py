"""Locate the first differing retained bytecode section and changed fields."""
from hashlib import sha256
from pathlib import Path
import json
import struct
import sys

sections = (
    "kinds", "constants", "symbols", "mutable_symbols", "instructions",
    "dictionary", "requirements", "schemas", "artifact_constants",
    "inputs", "slots", "producers", "nodes", "bindings", "outputs",
    "constraints", "operations", "contracts",
)

def read(path):
    data = Path(path).read_bytes()
    assert data[:4] == b"MECH"
    count, start = struct.unpack_from("<II", data, 24)
    assert count == len(sections)
    result = {}
    for i, name in enumerate(sections):
        kind, offset, count, _ = struct.unpack_from("<QQQQ", data, start + i * 32)
        assert kind & 0xffffffff == i + 1
        result[name] = data[offset:offset + count]
    return result

def changes(a, b, path=()):
    if a == b:
        return
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for key in a:
            yield from changes(a[key], b[key], (*path, key))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from changes(x, y, (*path, i))
    else:
        yield {"field":path, "source": repr(a)[:240], "frozen":repr(b)[:240]}

current, frozen = tuple(map(read, sys.argv[1:]))
rows = {}
for name in sections:
    a, b = current[name], frozen[name]
    if a != b:
        rows[name] = {
            "source_sha256": sha256(a).hexdigest(),
            "frozen_sha256": sha256(b).hexdigest(),
            "differences": [
                {"offset":i, "source":x, "frozen":y}
                for i, (x, y) in enumerate(zip(a, b)) if x != y
            ] if name == "contracts" else list(changes(json.loads(a), json.loads(b))),
        }
print(json.dumps(rows, indent=2))
