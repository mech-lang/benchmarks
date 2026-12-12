from pathlib import Path
from hashlib import sha256
import json
import re
import sys

work, library = map(Path, sys.argv[1:])
destination = work / "weighted-config"
destination.mkdir()
profiles = destination / "profiles"
profiles.mkdir()
for path in (library / "profiles").glob("*.json"):
    (profiles / path.name).symlink_to(path)
config = (work / "rebound-config/compiler.mcfg").read_text()
pins = {
    "mech_compact_numeric_488_vector": "9a3ea0f82021f70de3e9f12104ca072b4dc168dc4c73a004aca8f7c856940445",
    "mech_compact_numeric_3022_no_growth_composed": "b9efeef548384902b846d7217a4d6f6f81b302a53f22bd464948681fbd9e4f75",
}
changes = {}
for symbol, pin in pins.items():
    data = json.loads((profiles / f"{pin}.json").read_bytes())
    dumped = (work / f"unweighted-level12/{symbol}.vcode").read_text()
    code = dumped.split(";; REGALLOC_INPUT_BEGIN\n", 1)[1].split(";; REGALLOC_INPUT_END\n", 1)[0]
    pattern = r"(\s+Inst \d+: movz %v\d+, #)(\d+)(, LSL #(16|32|48))?"
    changes[symbol] = []
    for old, new in zip(data["expected_vcode"].splitlines(), code.splitlines(), strict=True):
        if old == new:
            continue
        left, right = re.fullmatch(pattern, old), re.fullmatch(pattern, new)
        assert left and right and left[1] == right[1] and left[3] == right[3], (symbol, old, new)
        assert int(right[2])-int(left[2]) == 13 and left[3] is None, (symbol, old, new)
        changes[symbol].append([old, new])
    assert len(data["block_frequencies"]) == len(re.findall(r"(?m)^Block \d+\(", code))
    data["expected_vcode"] = code
    payload = (json.dumps(data, separators=(",", ":")) + "\n").encode()
    digest = sha256(payload).hexdigest()
    (profiles / f"{digest}.json").write_bytes(payload)
    assert config.count(pin) == 2
    config = config.replace(pin, digest)
    print(symbol, len(changes[symbol]), "relocated source-origin constants", digest, flush=True)
(destination / "compiler.mcfg").write_text(config)
(destination / "source-origin-profile-differences.json").write_text(json.dumps(changes,indent=2)+"\n")
