from pathlib import Path
import re, subprocess, json
import sys

symbols = sys.argv[6]

def section(path):
    result = subprocess.check_output(["otool", "-tv", str(path)], text=True)
    p = result.split("_" + symbols + ":\n", 1)[1]
    next_symbol = re.search(r"(?m)^\S.*:\n", p)
    return p[:next_symbol.start()] if next_symbol else p

def instructions(path):
    listing = section(path)
    words = []
    for line in listing.splitlines():
        found = re.match(r"^([0-9a-f]{16})\s+([0-9a-f]{8})(?:\s|$)", line)
        if found:
            words.append(tuple(int(x,16) for x in found.groups()))
    if not words:
        # otool -tv renders mnemonics on modern Apple tools. The -t
        # dump includes exact little-endian bytes for the whole text.
        line = listing.splitlines()[0].split()
        start = int(line[0], 16)
        addresses = [int(row.split()[0], 16) for row in listing.splitlines() if row]
        end = addresses[-1] + 4
        raw_output = subprocess.check_output(["otool", "-t", str(path)], text=True)
        data = b"".join(bytes.fromhex("".join(row.split()[1:]))
                        for row in raw_output.splitlines()
                        if re.match(r"^[0-9a-f]{16}\s+[0-9a-f ]+$", row))
        assert data and 0 <= start < end <= len(data), (path, start, end, len(data))
        return [int.from_bytes(data[i:i+4], "big") for i in range(start, end, 4)]
    return [word for _, word in words]

def displacement(word, shift, length):
    field = (word >> shift) & ((1 << length) - 1)
    return (field ^ (1 << (length-1))) - (1 << (length-1))

def heads(path):
    words = instructions(path)
    pools = [(index + displacement(word,5,19))*4 for index, word in enumerate(words)
             if word & 0x3b00_0000 == 0x1800_0000]
    # The observed phase has a contiguous terminal pool. In-arm literal
    # words in the pool do not introduce lower instruction offsets.
    pool = min(at for at in pools if 0 < at < len(words) * 4)
    assert 0 < pool < len(words) * 4, (path, pool, len(words))
    words = words[:pool // 4]
    while words[-1] == 0xd503201f:
        words.pop()
    targets = {0}
    breaks = []
    for i, word in enumerate(words):
        if word & 0xfc00_0000 == 0x1400_0000:
            shift, length = 0, 26
        elif word & 0xff00_0010 == 0x5400_0000 or word & 0x7e00_0000 == 0x3400_0000:
            shift, length = 5, 19
        elif word & 0x7e00_0000 == 0x3600_0000:
            shift, length = 5, 14
        else:
            shift, length = 0, 0
        terminal = word & 0xffff_fc1f == 0xd65f_0000 or word in (0xd65f_0bff, 0xd65f_0fff)
        terminal |= word & 0xffe0_001f == 0xd420_0000 or word & 0xffff_0000 == 0
        if length:
            target = i + displacement(word, shift, length)
            assert 0 <= target < len(words), (path, i, target, pool)
            targets.add(target * 4)
            breaks.append((i * 4, target * 4))
        if (length or terminal) and i + 1 < len(words):
            targets.add((i + 1) * 4)
    return sorted(targets), pool

def labels(path):
    vcode = (path / (symbols + ".vcode")).read_text()
    info = re.findall(r"(?m)^;; REGALLOC_BLOCK (\d+) offset=(\d+) ir=(\S+) successors=(.*)$", vcode)
    return [(int(i), int(at), block, edges) for i, at, block, edges in info]


from collections import defaultdict
from hashlib import sha256
old, variant, mapping_file, old_profile, target = map(Path, sys.argv[1:6])
profile = json.loads(old_profile.read_bytes())
old_heads, old_pool = heads(old / "diagnostic.o")
new_heads, new_pool = heads(variant / "diagnostic.o")
if sorted(profile["order"]) != old_heads or profile["literal_offset"] != old_pool:
    # Match the final-emission relocation accepted by Cranelift for the old
    # weighted body. It permits one removed head and monotone suffix growth.
    original = sorted(profile["order"])
    previous_pool = profile["literal_offset"]
    delta = old_pool - previous_pool
    extra = len(original) - len(old_heads)
    assert extra in (0, 1) and delta and delta % 4 == 0
    assert original[0] == 0 and len(set(original)) == len(original)
    assert all(at < previous_pool and at % 4 == 0 for at in original)
    direction = 1 if delta > 0 else -1
    choices = []
    for removed in original[1:] if extra else (None,):
        pairs = list(zip((at for at in original if at != removed), old_heads, strict=True))
        offsets = [(new - old) * direction for old, new in pairs]
        if offsets == sorted(offsets) and offsets[0] >= 0 and offsets[-1] == abs(delta):
            choices.append((removed, dict(pairs)))
    assert len(choices) == 1, (symbols, extra, delta, len(choices))
    removed, moved = choices[0]
    profile["order"] = [moved[at] for at in profile["order"] if at != removed]
    profile["literal_offset"] = old_pool
    assert sorted(profile["order"]) == old_heads
    print(f"{symbols} previous layout recovered at pool {old_pool}, removed head {removed}")
old_offsets = {i: offset for i, offset, _, _ in labels(old)}
new_offsets = {i: offset for i, offset, _, _ in labels(variant)}
forward, inverse = defaultdict(set), defaultdict(set)
for new, prior in json.loads(mapping_file.read_bytes())["matches"].items():
    a, b = old_offsets[prior], new_offsets[int(new)]
    if a in old_heads and b in new_heads:
        forward[a].add(b)
        inverse[b].add(a)
mapped = {0: 0}
for a, bs in forward.items():
    if a and len(bs) == 1:
        b = next(iter(bs))
        if b and len(inverse[b]) == 1:
            mapped[a] = b
assert len(set(mapped.values())) == len(mapped)
by_new = {after: before for before, after in mapped.items()}
clusters = {old: [] for old in mapped}
near = 0
for head in new_heads:
    near = by_new.get(head, near)
    clusters[near].append(head)
order = [head for old in profile["order"] for head in clusters.get(old, ())]
assert order[0] == 0 and sorted(order) == new_heads
data = (json.dumps(dict(profile, order=order, literal_offset=new_pool),separators=(",", ":")) + "\n").encode()
digest = sha256(data).hexdigest()
target.mkdir()
(target / "profiles").mkdir()
for p in (variant / "profiles").glob("*.json"):
    (target / "profiles" / p.name).symlink_to(p.resolve())
destination = target / "profiles" / (digest + ".json")
if destination.exists():
    assert destination.read_bytes() == data
else:
    destination.write_bytes(data)
cfg = (variant / "compiler.mcfg").read_text()
position = "    phase_block_layout: [\n"
assert cfg.count(position) == 1
set_profile = f"""      {{
        symbol: :{symbols}
        path: "profiles/{digest}.json"
        sha256: "{digest}"
      }}
"""
(target / "compiler.mcfg").write_text(cfg.replace(position, position + set_profile))
(target / "layout-mapping.json").write_text(json.dumps(dict(original_profile_sha256=sha256(old_profile.read_bytes()).hexdigest(),
    original_native_heads=len(old_heads), candidate_native_heads=len(new_heads), matched_native_heads=len(mapped),
    mapped=mapped, clusters=clusters, ported_profile_sha256=digest), indent=2) + "\n")
print("Matched native block entries", len(mapped), "of", len(new_heads))
