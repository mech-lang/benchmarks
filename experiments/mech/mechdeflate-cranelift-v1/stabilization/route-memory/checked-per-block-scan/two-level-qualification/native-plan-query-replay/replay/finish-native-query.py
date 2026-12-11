
from pathlib import Path
import os
import shlex
import subprocess
import sys
import time

root = Path(__file__).parent
stage = root / "native-source-query"
tree = stage / "gpu/src/native_artifact/program/compact"
p = tree / "parallel.rs"
values = p.read_text()
for source, target in [
    ("    push: usize,\n    output: u32,", "    push: usize,\n    collection_element: bool,\n    output: u32,"),
    ("            push: region.push as usize,\n", "            push: region.push as usize,\n            collection_element: true,\n"),
    ("            symbol: symbol.into(), body, push, output, inputs,\n", "            symbol: symbol.into(), body, push, output, inputs, collection_element: false,\n"),
    ("            Some(self.body),\n", "            self.collection_element.then_some(self.body),\n"),
]:
    assert values.count(source) == 1, source
    values = values.replace(source, target)
p.write_text(values)
failure = stage / "skip-start-refusal.log"
assert not failure.exists()
(stage / "source.log").rename(failure)
env = {**os.environ, "CARGO_PKG_VERSION": "0.3.5",
       "CARGO_MANIFEST_DIR": str(Path.cwd() / "hosts/gpu"), "MECH_INLINE_OWNER_RECORDS":"12"}
gpu = shlex.split((stage / "gpu.command").read_text())
gpu.remove("-Zno-parallel-backend")
gpu[gpu.index("opt-level=2")] = "opt-level=1"
gpu[-1] = str(stage / "libmech_gpu_checked_entry.rlib")
frontier = shlex.split((stage / "frontier.command").read_text())
frontier = [
    "mech_gpu=" + gpu[-1] if a.startswith("mech_gpu=") else a
    for a in frontier
]
frontier[-1] = str(stage / "compiler-ready")
source = shlex.split((stage / "source.command").read_text())
source[0] = frontier[-1]
for name, args in [("gpu-ready", gpu), ("frontier-ready", frontier), ("source", source)]:
    (stage / (name + ".command")).write_text(shlex.join(args)+"\n")
    start = time.monotonic()
    with (stage / (name + ".log")).open("wb") as f:
        result = subprocess.run(args, env=env, stdout=f, stderr=subprocess.STDOUT)
    print(name, result.returncode, round(time.monotonic()-start, 3), flush=True)
    if result.returncode:
        print((stage / (name + ".log")).read_text()[-3200:])
        sys.exit(result.returncode)
