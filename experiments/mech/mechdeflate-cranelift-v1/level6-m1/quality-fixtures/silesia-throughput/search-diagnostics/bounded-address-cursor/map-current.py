"""Reproduce the qualified native object with passive source locations."""

import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfileobj
from subprocess import STDOUT, run


stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
current = json.loads((root / "latest-qualified.json").read_text())
artifact = Path(current["artifact"])
mapping = stage / "mapping"
mapping.mkdir()
for name in ("before-cleanup.clif", "source-cfg.json"):
    (mapping / name).symlink_to("/dev/null")
source = root / "passive-source-locations/emit-passive.gz"
driver = stage / "emit-passive"
with gzip.open(source, "rb") as data, driver.open("xb") as binary:
    copyfileobj(data, binary)
driver.chmod(0o755)
settings = [f"{name}={value}" for name, value in re.findall(
    r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', (artifact / "compiler.mcfg").read_text())]
settings.extend(("MECH_COMPACT_PASSIVE_SOURCELOCS=1", f"MECH_COMPACT_ROUTE_DUMP={mapping}"))
output = stage / "mapped-native"
with (stage / "map.log").open("w") as log:
    run([driver, artifact / "program.mecb", output, *settings], cwd=lab, stdout=log, stderr=STDOUT, check=True)
original = (artifact / "native/program.o").read_bytes()
mapped = (output / "program.o").read_bytes()
print("original object", sha256(original).hexdigest(), "mapped", sha256(mapped).hexdigest(), flush=True)
assert mapped == original
