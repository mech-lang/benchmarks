from hashlib import sha256
from pathlib import Path
import json
import os
import struct
import subprocess
import sys
import zlib

job, earlier, trial, ref = map(Path, sys.argv[1:])
standard = job / "standard-package"
pkg = standard / "relocated/mechdeflate"
base = earlier / "standard-package/relocated/mechdeflate"
program6 = pkg / "levels/6/program.o"
program12 = pkg / "build/program.o"
old12 = base / "build/program.o"
new6 = trial / "checked-level6-export/diagnostic.o"

def mach_text(path):
    raw = path.read_bytes()
    header = struct.unpack_from("<8I", raw)
    assert header[0] == 0xfeedfacf
    command = 32
    for _ in range(header[4]):
        kind, size = struct.unpack_from("<2I", raw, command)
        if kind == 0x19:
            count = struct.unpack_from("<I", raw, command + 64)[0]
            for index in range(count):
                offset = command + 72 + index * 80
                name, segment, _, length, start = struct.unpack_from("<16s16sQQI", raw, offset)
                if name.rstrip(b'\0') == b"__text" and segment.rstrip(b'\0') == b"__TEXT":
                    return raw[start:start+length]
        command += size
    raise ValueError(f"missing text section in {path}")

assert mach_text(program12) == mach_text(Path('/private/tmp/mechdeflate-quick-20261211/level12-empty-payload-flush/bound-reversal/diagnostic.o')), "Level 12 differs from the checked pricing candidate"
assert mach_text(program6) == mach_text(Path('/private/tmp/mechdeflate-quick-20261211/level12-empty-payload-flush/level6-bound/diagnostic.o')), "Level 6 object differs from the checked Huffman candidate"
report = json.loads((pkg/"levels/6/checked-compiler-report.json").read_bytes())
bounds = [x["checked_resources"]["production_selected"]["stack"]
          for x in report["object_attempts"]
          if "striped_index" in x.get("checked_resources", {})]
assert len(bounds) == 1 and bounds[0] <= 65536, bounds

cases = json.loads((ref/"level6/fixtures.json").read_bytes())
fixture = next(x for x in cases if x["name"]=="prefix-natural-131072")
before = Path(fixture["prefix"]).read_bytes()
source = Path(fixture["input"]).read_bytes()
expected = json.loads((ref/"level6/verified.json").read_bytes())["fixtures"][fixture["name"]]["mech"]
actor = standard / "public-drivers/level6-actor"
launch = dict(
    stack_bytes=bounds[0],
    level6_text_sha256=sha256(mach_text(program6)).hexdigest(),
    level12_object_sha256=sha256(program12.read_bytes()).hexdigest(),
    actor_sha256=sha256(actor.read_bytes()).hexdigest(),
    observations=[],
)
for failure in (0,1):
    env = dict(os.environ,DYLD_INSERT_LIBRARIES=str(Path('/private/tmp/mechdeflate-quick-20261211/parallel-index-production/worker-activity/observe.dylib')),
               MECH_TEST_STRIPE_FAILURE=str(failure))
    response = subprocess.run(
        [actor,fixture['input'],fixture['prefix'],str(fixture['capacity']),"--verify"],
        env=env,capture_output=True,check=True,
    )
    workers = 1 if failure == 0 else 0
    assert response.stderr.strip() == f"worker_threads_created={workers}".encode(), response.stderr
    assert response.stdout.startswith(before)
    raw = response.stdout[len(before):]
    assert {"bytes":len(raw),"sha256":sha256(raw).hexdigest()} == expected
    inflate = zlib.decompressobj(-15)
    assert inflate.decompress(raw) + inflate.flush() == source
    assert inflate.eof and not inflate.unused_data and not inflate.unconsumed_tail
    launch["observations"].append(dict(failure_at=failure or None,workers=workers,stream=expected))
(job/"worker-activation-and-fallback.json").write_text(json.dumps(launch, indent=2)+"\n")
print("Standard C11 activation, fallback and exact stream verified at native stack", bounds[0])
