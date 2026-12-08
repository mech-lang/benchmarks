"""Preserve the allocator's loop weights and raise uses of the shared input limit."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

stage = Path("silesia-throughput/suffix-register-weights")
dump = (stage / "mapping/native-vcode.asm").read_text()
expected, blocks = dump.split(";; REGALLOC_INPUT_BEGIN\n", 1)[1].split(";; REGALLOC_INPUT_END\n", 1)
rows = re.findall(r"^;; REGALLOC_BLOCK (\d+) offset=(\d+) ir=\S+ successors=\[([^\]]*)\]$", blocks, re.M)
successors = [
    [int(target) for target in re.findall(r"Block\((\d+)\)", edges)]
    for index, offset, edges in rows
]
assert [int(index) for index, _, _ in rows] == list(range(len(rows)))
entry = int(re.search(r"^  Entry block: (\d+)$", expected, re.M)[1])
predecessors = [[] for _ in rows]
for node, children in enumerate(successors):
    for child in children:
        predecessors[child].append(node)

# Match the allocator's entry traversal and backedge classification.
postorder = []
visited = {entry}
stack = [(entry, iter(successors[entry]))]
while stack:
    node, children = stack[-1]
    child = next(children, None)
    if child is None:
        postorder.append(node)
        stack.pop()
    elif child not in visited:
        visited.add(child)
        stack.append((child, iter(successors[child])))

order = list(reversed(postorder))
rank = {node: index for index, node in enumerate(order)}
parent = {entry: entry}
def intersect(a, b):
    while a != b:
        if rank[a] > rank[b]:
            a = parent[a]
        else:
            b = parent[b]
    return a

changed = True
while changed:
    changed = False
    for node in order[1:]:
        incoming = [pred for pred in predecessors[node] if pred in parent]
        root, *rest = incoming
        for pred in rest:
            root = intersect(root, pred)
        if parent.get(node) != root:
            parent[node] = root
            changed = True

latches = defaultdict(set)
natural = True
for node in order:
    for target in successors[node]:
        if rank[target] <= rank[node]:
            dominator = node
            while rank[dominator] > rank[target]:
                dominator = parent[dominator]
            if dominator == target:
                latches[target].add(node)
            else:
                natural = False

natural_depths = [0] * len(rows)
for header, tails in latches.items():
    members = {header}
    pending = list(tails)
    while pending:
        node = pending.pop()
        if node in members or node not in visited:
            continue
        members.add(node)
        pending.extend(predecessors[node])
    for node in members:
        natural_depths[node] += 1

depths = natural_depths.copy()
if not natural:
    # The allocator uses this layout estimate for irreducible graphs.
    incoming, outgoing = ([0] * len(rows) for _ in range(2))
    for node, targets in enumerate(successors):
        for target in targets:
            if target <= node:
                incoming[target] += 1
                outgoing[node] += 1
    pending = []
    for index in range(len(rows)):
        if incoming[index]:
            pending.append(incoming[index])
        depths[index] = len(pending)
        for _ in range(outgoing[index]):
            if not pending:
                break
            pending[-1] -= 1
            if pending[-1] == 0:
                pending.pop()

frequencies = [4 ** min(depth, 10) for depth in depths]
code = expected.split("\nRegister operands:", 1)[0]
vcode = re.split(r"^Block (\d+)\(", code, flags=re.M)
body = {int(num): code for num, code in zip(vcode[1::2], vcode[2::2])}
offsets = {int(index): int(offset) for index, offset, _ in rows}
samples = [261204, 262616]
anchor_instructions = [code for index, code in body.items() if offsets[index] in samples]
bounds = [
    {int(reg) for reg in re.findall(r"subs xzr, %v\d+, %v(\d+)\b", code)}
    for code in anchor_instructions
]
nonempty = [regs for regs in bounds if regs]
bound, = set.intersection(*nonempty)
assert re.search(rf"^  Inst \d+: sub %v{bound}, %v\d+, #4$", code, re.M)
compare = re.compile(rf"subs xzr, %v\d+, %v{bound}\b")
using_bound = [index for index, text in body.items() if compare.search(text)]
assert len(using_bound) > 2

weighted = frequencies.copy()
for index in using_bound:
    weighted[index] = min(16 * weighted[index], 2**20)

# Give the compared blocks relative weight even when the layout estimate
# saturates. Preserve the lower part of the original weighting curve.
comparison_priority = [min(weight, 4**8) for weight in frequencies]
for index in using_bound:
    comparison_priority[index] = frequencies[index]

# Keep the natural loops proved by dominance when the full graph has
# irreducible regions. Give cyclic components at least one level.
component_depths = natural_depths.copy()
classified = set()
for node in order:
    if node in classified:
        continue
    classified.add(node)
    component = [node]
    pending = [node]
    while pending:
        for pred in predecessors[pending.pop()]:
            if pred in visited and pred not in classified:
                classified.add(pred)
                pending.append(pred)
                component.append(pred)
    if len(component) > 1 or node in successors[node]:
        for member in component:
            component_depths[member] = max(1, component_depths[member])
loop_membership = [4 ** min(depth, 10) for depth in component_depths]

weights = {}
for name, weights_list in (
    ("control", frequencies),
    ("input-limit", weighted),
    ("comparison-priority", comparison_priority),
    ("loop-membership", loop_membership),
):
    profile = stage / f"{name}.json"
    profile.write_text(json.dumps({"expected_vcode": expected, "block_frequencies": weights_list}) + "\n")
    weights[name] = sha256(profile.read_bytes()).hexdigest()
receipt = {
    "base_vcode_sha256": sha256(expected.encode()).hexdigest(),
    "block_count": len(rows),
    "reachable_blocks": len(visited),
    "reducible": natural,
    "bound": bound,
    "sample_offsets": samples,
    "weight_factor": 16,
    "blocks_at_baseline_ceiling": frequencies.count(2**20),
    "blocks_at_loop_membership_ceiling": loop_membership.count(2**20),
    "comparison_blocks": [
        {"block": index, "byte_offset": offsets[index], "original_depth": depths[index],
         "baseline_weight": frequencies[index], "comparison_weight": weighted[index],
         "relative_comparison_weight": comparison_priority[index],
         "loop_membership_weight": loop_membership[index]}
        for index in using_bound
    ],
    "weight_sha256": weights,
}
(stage / "profiles.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(f"Weighted {len(using_bound)} comparisons in {len(rows)} lowered blocks.", flush=True)
