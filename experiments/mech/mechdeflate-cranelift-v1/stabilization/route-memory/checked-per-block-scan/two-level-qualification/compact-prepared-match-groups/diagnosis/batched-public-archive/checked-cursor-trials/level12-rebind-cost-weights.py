from hashlib import sha256
import json
from pathlib import Path
import re
import sys

trial, lib = map(Path, sys.argv[1:])
phase = "mech_compact_numeric_3022_no_growth_composed"
pin = "dabf2733c1fa9a06dcc55176e438d1779aa800bacd300f0583138ce88b7da958"
saved = json.loads((lib / "profiles" / f"{pin}.json").read_bytes())


def register_code(mode):
    data = (trial / mode / (phase + ".vcode")).read_text()
    return data.split(";; REGALLOC_INPUT_BEGIN\n", 1)[1].split(";; REGALLOC_INPUT_END\n", 1)[0]


def blocks(code):
    parts = re.split(r"(?m)^Block (\d+)\(", code)
    for index, body in zip(parts[1::2], parts[2::2]):
        k = re.search(r"original IR block: block(\d+)", body)
        yield (int(index), (
            int(k[1]) if k else None,
            tuple(map(int, re.findall(r"successor: Block (\d+)\(", body))),
        ))


control = register_code("unweighted-control")
candidate = register_code("unweighted-cost")
assert control == saved["expected_vcode"]
old, new = dict(blocks(control)), dict(blocks(candidate))
assert len(old) == len(new) == 294
matches = {i: i for i in range(275)}
for i in range(275):
    prior_ir, prior_edges = old[i]
    new_ir, new_edges = new[i]
    assert prior_ir == new_ir or (i in (2, 3, 4, 64) and new_ir == prior_ir + 1), i
    assert new_edges == prior_edges or (i == 274 and prior_edges == (282,) and new_edges == (280,)), i

# The pair body and its scalar re-entry retain the old branch meanings.
# Carry weights by that meaning for the rewritten pair loop. The fallback
# now shares one block to reconstruct both logical cursors.
matches.update({
    275: 279, 276: 281, 277: 275, 278: 276, 279: 282, 280: 282,
    281: 283, 282: 284, 283: 285, 284: 286, 285: 287, 286: 288,
    287: 289, 288: 290, 289: 291, 290: 292, 291: 293, 292: 277, 293: 278,
})
assert set(matches) == set(new)
layout_matches = {i: n for i, n in matches.items() if i not in (276, 278, 279)}
assert len(set(layout_matches.values())) == len(layout_matches)

out = trial / "weighted-cost"
out.mkdir()
profiles = out / "profiles"
profiles.mkdir()
for key in (lib / "profiles").glob("*.json"):
    (profiles / key.name).symlink_to(key)
weights = [saved["block_frequencies"][matches[i]] for i in range(len(new))]
selected = dict(expected_vcode=candidate, block_frequencies=weights)
payload = (json.dumps(selected, separators=(",", ":")) + "\n").encode()
digest = sha256(payload).hexdigest()
(profiles / f"{digest}.json").write_bytes(payload)
config = (trial / "unlaid-cost/compiler.mcfg").read_text()
assert config.count(pin) == 2
(out / "compiler.mcfg").write_text(config.replace(pin, digest))
(out / "correspondence.json").write_text(json.dumps({
    "matches": layout_matches,
    "block_weights": matches,
    "old_profile": pin,
    "new_profile": digest,
}, indent=2) + "\n")
