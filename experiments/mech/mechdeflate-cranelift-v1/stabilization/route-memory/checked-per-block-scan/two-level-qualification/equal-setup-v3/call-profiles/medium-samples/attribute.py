"""Attribute the two read-only scalar reductions in this one pinned diagnostic."""
from collections import Counter
import re
from pathlib import Path

# Half-open address ranges in the linked image identified by pin.json.
# Each pair contains the header/body and the separate loop back edge.
LOOPS = {
    "6-128-biased-dynamic": {
        "simple": ((0x101204bec, 0x101204c40), (0x1012087f0, 0x101208804)),
        "shifted": ((0x101204b04, 0x101204b84), (0x101208804, 0x101208818)),
    },
    "6-prefix-periodic-1024": {
        "simple": ((0x1011f59a0, 0x1011f59f0), (0x1011f9a90, 0x1011f9aa8)),
        "shifted": ((0x1011f58a4, 0x1011f5924), (0x1011f9aa8, 0x1011f9ac0)),
    },
}
for name, loops in LOOPS.items():
    lines = (Path(__file__).resolve().parent / "m1" / (name + ".txt")).read_text().splitlines()
    expected = int(lines[2].split()[1])
    if expected != len(lines) - 3:
        raise ValueError("truncated sample")
    counts = Counter(int(pc, 16) for pc in lines[3:] if re.fullmatch("[0-9a-f]+", pc))
    for loop, parts in loops.items():
        n = sum(count for pc, count in counts.items() if any(a <= pc < b for a, b in parts))
        print(name, loop, n, f"{100*n/expected:.2f}%")
