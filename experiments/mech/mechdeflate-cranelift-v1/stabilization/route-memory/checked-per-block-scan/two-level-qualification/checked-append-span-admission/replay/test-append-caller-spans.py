from pathlib import Path
import os, shlex, subprocess, sys
from time import monotonic

release, out = map(Path, sys.argv[1:3])
out.mkdir()
args = shlex.split((release / "regressions/checked-entry-unit-build.command").read_text())
args.remove("-Zno-parallel-backend")
args[-1] = str(out / "mech-gpu-tests")
(out / "build.command").write_text(shlex.join(args) + "\n")
env = dict(os.environ, CARGO_PKG_VERSION="0.3.5", CARGO_MANIFEST_DIR=str(Path.cwd() / "hosts/gpu"))
started = monotonic()
with (out / "build.log").open("wb") as log:
    compile = subprocess.run(args, env=env, stdout=log, stderr=subprocess.STDOUT)
print("test build", compile.returncode, round(monotonic() - started, 2), flush=True)
if compile.returncode:
    print((out / "build.log").read_text()[-2500:], flush=True)
    sys.exit(compile.returncode)
for key in ("append_run::", "phases::", "compact::checked_entry"):
    command = [args[-1], key, "--test-threads=1"]
    with (out / (key.replace(":", "_") + ".log")).open("wb") as log:
        test = subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT)
    print((out / (key.replace(":", "_") + ".log")).read_text()[-1200:], flush=True)
    if test.returncode:
        sys.exit(test.returncode)
