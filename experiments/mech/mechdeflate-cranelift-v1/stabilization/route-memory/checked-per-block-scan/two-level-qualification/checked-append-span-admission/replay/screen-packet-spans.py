from hashlib import sha256
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import zlib

scratch = Path(__file__).parent
candidate, package, reference, drivers, out = map(Path, sys.argv[1:6])
out.mkdir()
data = json.loads((scratch / "level12-xray-transfer/inputs.json").read_text())
peer = data["actors"]["libdeflate"]
digest = lambda data: sha256(data).hexdigest()
hash_file = lambda path: digest(path.read_bytes())
assert hash_file(Path(peer["path"])) == peer["sha256"]
archive = package / "lib/libmechdeflate.a"
program = package / "build/program.o"
actors = {
    "prior": {"object": str(program), "sha256": hash_file(program)},
    "candidate": {"object": str(candidate), "sha256": hash_file(candidate)},
    "libdeflate": peer,
}
assert actors["prior"]["sha256"] != actors["candidate"]["sha256"]
result = {"archive": str(archive), "archive_sha256": hash_file(archive), "actors": actors, "rows": {}}
for label in ("prior", "candidate"):
    obj = actors[label]["object"]
    exe = out / label
    link_map = out / (label + ".map")
    args = [
        "cc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
        "-I" + str(package / "include"), str(drivers / "silesia-public.c"),
        obj, str(archive), "-liconv", "-lresolv", f"-Wl,-map,{link_map}", "-o", str(exe),
    ]
    (out / (label + ".command")).write_text(shlex.join(args) + "\n")
    with (out / (label + ".stderr")).open("wb") as log:
        subprocess.run(args, stderr=log, check=True)
    actors[label]["path"] = str(exe)
    actors[label]["executable_sha256"] = hash_file(exe)
    linked = link_map.read_text(encoding="latin-1")
    assert "[  2] " + obj in linked or obj in linked.split("# Sections:")[0]
    assert not any(line.rstrip().endswith("(program.o)")
                   for line in linked.split("# Sections:")[0].splitlines())

env = dict(os.environ, MECHDEFLATE_LEVEL="12")
manifest = json.loads((reference / "silesia/corpus.json").read_text())["files"]
streams = json.loads((reference / "level12-reference.json").read_text())["silesia_independent_inflation"]
orders = [
    ["prior", "candidate", "libdeflate"],
    ["candidate", "libdeflate", "prior"],
    ["libdeflate", "prior", "candidate"],
]
for i, name in enumerate(sys.argv[6:] or ["x-ray", "sao", "mr"]):
    path = reference / "silesia" / name
    source = path.read_bytes()
    assert digest(source) == manifest[name]["sha256"]
    row = {"order": orders[i % len(orders)], "actors": {}}
    for label in row["order"]:
        command = [actors[label]["path"], str(path)]
        expected = streams[name]["libdeflate" if label == "libdeflate" else "F"]
        ready, response = subprocess.check_output(command, input=b"NQ", env=env).splitlines()
        ns, size = map(int, response.split())
        assert ready == b"READY" and size == expected["bytes"] and ns > 0
        stream = subprocess.check_output(command + ["--verify"], env=env)
        assert digest(stream) == expected["sha256"] and zlib.decompress(stream, -15) == source
        row["actors"][label] = {
            "ns": ns, "bytes": size, "sha256": expected["sha256"], "independently_inflated": True,
        }
        result["rows"][name] = row
        (out / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(name, {label: round(r["ns"] / 1e6, 3) for label, r in row["actors"].items()}, flush=True)
