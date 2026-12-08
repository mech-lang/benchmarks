"""Find direct phase arguments used exclusively on error-returning routes."""

from collections import defaultdict
import json
from pathlib import Path
import re

stage = Path(__file__).resolve().parent
directory = stage / "direct-and-register-resume/capture-report"
summary = {}
for capture_file in sorted(directory.glob("*.json")):
    text = capture_file.with_suffix(".clif").read_text()
    block_pattern = r"^block(\d+)(?:\(([^)]*)\))?(?: cold)?:\n"
    pieces = re.split(block_pattern, text, flags=re.M)
    blocks = {int(num): body for num, args, body in zip(pieces[1::3], pieces[2::3], pieces[3::3])}
    entry_args = re.findall(r"\bv\d+\b", pieces[2])
    aliases = dict(re.findall(r"^\s+(v\d+) -> (v\d+)\s*$", text, flags=re.M))

    def original(value):
        while value in aliases:
            value = aliases[value]
        return value

    predecessors = defaultdict(set)
    exits = defaultdict(set)
    uses = defaultdict(set)
    for block, body in blocks.items():
        instructions = [line.strip() for line in body.splitlines()
                        if line.startswith("    ") and " -> " not in line]
        terminal, _, constants = instructions[-1].partition("  ;")
        if terminal.startswith("return "):
            tag = re.match(r"return (v\d+)\b", terminal)[1]
            assert (value := re.search(rf"\b{tag} = (\d+)\b", constants)), terminal
            exits[int(value[1])].add(block)
        else:
            for target in re.findall(r"\bblock(\d+)\b", terminal):
                predecessors[int(target)].add(block)
        for line in instructions:
            code = line.split("  ;")[0]
            _, sep, operands = code.partition(" = ")
            for value in re.findall(r"\bv\d+\b", operands if sep else code):
                uses[original(value)].add(block)

    reachable = defaultdict(set)
    for tag, ends in exits.items():
        pending = list(ends)
        while pending:
            block = pending.pop()
            if tag in reachable[block]:
                continue
            reachable[block].add(tag)
            pending.extend(predecessors[block])

    captures = json.loads(capture_file.read_text())
    assert len(entry_args) == len(captures)
    cold_only = []
    for arg, capture in zip(entry_args, captures):
        if uses[arg] and all(reachable[block] == {2} for block in uses[arg]):
            cold_only.append({**capture, "phase_argument": arg, "use_blocks": sorted(uses[arg])})
    summary[capture_file.stem] = {"capture_count": len(captures), "error_only": cold_only}

print(json.dumps(summary, indent=2))
