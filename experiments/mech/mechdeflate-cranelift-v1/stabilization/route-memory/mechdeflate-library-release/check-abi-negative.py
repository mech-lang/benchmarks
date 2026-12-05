"""Corrupt only a copy of the genuine v2 module fingerprint for a C binding test."""
from hashlib import sha256
from pathlib import Path
import json
import shlex
import shutil
import subprocess
import sys

package, consumer, work = map(lambda a: Path(a).resolve(), sys.argv[1:])
work.mkdir()

def run(*command, capture=False):
    print(shlex.join(map(str, command)), flush=True)
    return subprocess.run(command, cwd=work, check=True,
                          stdout=subprocess.PIPE if capture else None).stdout

manifest = json.loads((package / "manifest.json").read_text())
runtime_abi = bytes.fromhex(manifest["module"]["runtime_abi_sha256"])
archive = package / "lib/libmechdeflate.a"
golden_archive = sha256(archive.read_bytes()).hexdigest()
assert golden_archive == manifest["files_sha256"]["lib/libmechdeflate.a"]
module = run("ar", "-p", archive, "program.o", capture=True)
assert sha256(module).hexdigest() == manifest["module"]["sha256"]
assert module.count(runtime_abi) == 1
offset = module.index(runtime_abi)
bad = module[:offset] + bytes([module[offset] ^ 1]) + module[offset + 1:]
(work / "program.o").write_bytes(bad)
print(f"runtime_abi_offset={offset} wrong_module_sha256={sha256(bad).hexdigest()}", flush=True)
shutil.copy(archive, work / "runtime.a")
run("ar", "-d", "runtime.a", "program.o")
run("libtool", "-static", "-o", "negative.a", "runtime.a", "program.o")
run("cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-I", package / "include", consumer,
    "negative.a", *manifest["link_flags"], "-Wl,-map,negative.map", "-o", "negative")
run("./negative")
assert sha256(archive.read_bytes()).hexdigest() == golden_archive
