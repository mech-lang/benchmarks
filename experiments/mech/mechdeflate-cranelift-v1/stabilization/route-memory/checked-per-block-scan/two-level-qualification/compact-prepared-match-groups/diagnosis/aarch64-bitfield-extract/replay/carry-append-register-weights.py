from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

out = Path(sys.argv[1])
symbol = "mech_compact_numeric_3009_no_growth_composed"
previous = json.loads(Path(sys.argv[2]).read_text())
identity = (out / (symbol + ".vcode")).read_text().split(";; REGALLOC_INPUT_BEGIN\n", 1)[1]
identity = identity.split(";; REGALLOC_INPUT_END\n", 1)[0]

def blocks(vcode):
    parts = re.split(r"(?m)^Block (\d+)\(", vcode)
    result = []
    for index, body in zip(parts[1::2], parts[2::2]):
        ir = re.search(r"original IR block: (block\d+)", body)
        successors = tuple(map(int, re.findall(r"successor: Block (\d+)\(", body)))
        assert int(index) == len(result)
        result.append((ir.group(1) if ir else None, successors))
    return result

before, after = map(blocks, (previous["expected_vcode"], identity))
if before != after:
    print(len(before), len(after), "blocks")
    print([(i, a, b) for i, (a, b) in enumerate(zip(before, after)) if a != b][:12])
    sys.exit(2)
weights = previous["block_frequencies"]
assert len(weights) == len(after)
document = {"expected_vcode": identity, "block_frequencies": weights}
payload = (json.dumps(document, separators=(",", ":")) + "\n").encode()
target = out / (hashlib.sha256(payload).hexdigest() + ".json")
target.write_bytes(payload)
print(target)
