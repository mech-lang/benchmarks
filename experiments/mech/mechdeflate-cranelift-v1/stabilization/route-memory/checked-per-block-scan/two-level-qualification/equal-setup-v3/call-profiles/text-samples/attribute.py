"""Count PCs in disjoint ranges of the checked entry in this linked image only."""
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 0x101196E80
# Ranges use the object offsets of the Level 6 checked entry. The two back edges
# finish immediately before 0x55a44 and 0x55a74 in the unlinked object.
START = 0x1DC80
REGIONS = {
    "run_length_and_updates": [(0x50A6C, 0x50E70), (0x559D0, 0x55A74)],
    "write_items_before_store": [(0x53984, 0x53B88)],
    "write_items_byte_stores": [(0x53B88, 0x53C68)],
    "write_items_after_store": [(0x53C68, 0x53D0C)],
    "other_checked_entry": [(START, 0xA8580)],
}


def region(pc):
    try:
        offset = int(pc, 16) - BASE + START
    except ValueError:
        return None
    for name, intervals in REGIONS.items():
        if any(a <= offset < b for a, b in intervals):
            return name
    return None


if __name__ == "__main__":
    pin = json.loads((HERE / "pin.json").read_bytes())
    if hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != pin["binary"]:
        raise ValueError("expected original sampling executable")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["case", *REGIONS, "outside_entry"])
    for path in sorted((HERE / "m1").glob("6-*.txt")):
        pcs = path.read_text().splitlines()[3:]
        if len(pcs) != 12000:
            raise ValueError(path)
        found = [region(pc) for pc in pcs]
        writer.writerow([path.stem, *(found.count(k) for k in REGIONS), found.count(None)])
