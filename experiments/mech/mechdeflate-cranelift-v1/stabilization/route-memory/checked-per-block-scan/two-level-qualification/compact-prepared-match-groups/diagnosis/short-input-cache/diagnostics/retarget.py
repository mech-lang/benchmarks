from pathlib import Path
import re
import sys

library, dest = map(Path, sys.argv[1:])
dest.mkdir()
(dest/"profiles").symlink_to(library/"profiles", target_is_directory=True)
config = (library/"compiler.mcfg").read_text()

def phase(match):
    site = int(match[1])
    return f"mech_compact_numeric_{site + 13 if site > 150 else site}"

config = re.sub(r"mech_compact_numeric_(\d+)", phase, config)
changes = {
    "MECH_COMPACT_DIRECT_SCALAR_HOMES": lambda i: i + 6 if i > 1490 else i,
    "MECH_COMPACT_FIXED_TRANSFORMS": lambda i: i + 13 if i > 150 else i,
    "MECH_COMPACT_REFUSE_GENERAL_VECTORS": lambda i: i + 13 if i > 150 else i,
    "MECH_COMPACT_SHARE_CONTROLLER_WINDOWS": lambda i: i + 13 if i > 150 else i,
}
for setting, retarget in changes.items():
    key = rf'({setting}" value: ")([^"]+)'
    config, n = re.subn(key, lambda m: m[1]+re.sub(r"\d+",lambda n: str(retarget(int(n[0]))),m[2]),config)
    assert n == 1, (setting,n)
(dest/"compiler.mcfg").write_text(config)
