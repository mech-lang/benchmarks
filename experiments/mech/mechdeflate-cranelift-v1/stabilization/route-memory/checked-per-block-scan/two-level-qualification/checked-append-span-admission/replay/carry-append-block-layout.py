from pathlib import Path
import re, subprocess, json
import sys

out = Path(sys.argv[1])
symbols = "mech_compact_numeric_3009_no_growth_composed"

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

prior = Path(sys.argv[3]) if len(sys.argv) > 3 else out / "prior-unlaid"
weighted = out / "weighted"
before = json.loads(Path(sys.argv[2]).read_text())
old, old_pool = heads(prior / "diagnostic.o")
new, new_pool = heads(weighted / "diagnostic.o")
assert old_pool == before["literal_offset"], (old_pool, before["literal_offset"])
# Bind the previous saved order to the re-emitted, unlaid reference.
# The unlaid body combines two terminal labels. The other ordered heads
# agree up to the two emitted offsets shown below.
saved = sorted(before["order"])
assert len(saved) == len(old) + 2
assert all(emitted - pinned == (0 if pinned <= 140 else 4 if pinned <= 1632 else 8)
           for pinned, emitted in zip(saved, old))
saved_to_old = dict(zip(saved, old))
old_labels, new_labels = labels(prior), labels(weighted)
assert len(old_labels) == len(new_labels) == 294
assert [(i, block, edges) for i, _, block, edges in old_labels] == [
    (i, block, edges) for i, _, block, edges in new_labels]
mapped = {0: 0}
for at in old[1:]:
    candidates = set(after[1] for earlier, after in zip(old_labels, new_labels)
                     if earlier[1] == at and after[1] in new)
    if len(candidates) == 1:
        mapped[at] = candidates.pop()
    else:
        print("ambiguous", at, sorted(candidates))
left = set(new).difference(mapped.values())
print("heads", len(old), len(new), "mapped", len(mapped), "unassigned", sorted(left), "pools", old_pool, new_pool)
print("missing old", sorted(set(old).difference(mapped)))

# Keep the previous order for matched native heads. Within a gap, the
# emitted order retains branch subdivisions absent from the old profile.
known = sorted(mapped.items())
assert [cam for _, cam in known] == sorted(mapped.values())
replacement = {a: [b] for a,b in known}
boundaries = known + [(old_pool, new_pool)]
for (before_a, before_b), (after_a, after_b) in zip(boundaries, boundaries[1:]):
    old_gap = [a for a in old if before_a < a < after_a]
    new_gap = [b for b in new if before_b < b < after_b]
    if len(old_gap) == len(new_gap):
        replacement.update({a: [b] for a, b in zip(old_gap, new_gap)})
    elif len(old_gap) == 1:
        replacement[old_gap[0]] = new_gap
    elif not old_gap:
        replacement[before_a].extend(new_gap)
    else:
        raise AssertionError((before_a, after_a, old_gap, new_gap))

layout_order = [
    new_head
    for saved_head in before["order"] if saved_head in saved_to_old
    for new_head in replacement[saved_to_old[saved_head]]
]
assert layout_order[0] == 0 and sorted(layout_order) == new
layout = dict(before, order=layout_order, literal_offset=new_pool)
path = weighted / "mapped-layout.json"
path.write_text(json.dumps(layout, separators=(",", ":")) + "\n")
print(path)
