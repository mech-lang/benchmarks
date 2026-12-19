"""Generate the serial counterpart of the exact tuned Level 6 configuration."""
import re
from pathlib import Path
import sys

if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text()
    if 'MECH_COMPACT_HISTORY_WORKERS' in text:
        raise ValueError("unexpected non-default worker count")
    option = r'\{\s*name:\s*"MECH_COMPACT_STRIPED_INDEX_HISTORY"\s*value:\s*"1"\s*\}'
    updated, count = re.subn(option, '{ name: "MECH_COMPACT_HISTORY_WORKERS" value: "0" }', text)
    if count != 1 or 'MECH_COMPACT_STRIPED_INDEX_HISTORY' in updated:
        raise ValueError("unrecognized striped index option")
    with Path(sys.argv[2]).open("x") as f:
        f.write(updated)
