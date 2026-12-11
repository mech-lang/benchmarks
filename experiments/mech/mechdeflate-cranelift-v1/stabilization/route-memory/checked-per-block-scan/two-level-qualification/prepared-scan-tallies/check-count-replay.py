from pathlib import Path
import os, shlex, subprocess, sys, time

scratch = Path(__file__).parent
previous = scratch / "scoped-history-probe"
out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
env = {
    **os.environ, "CARGO_PKG_VERSION": "0.3.5",
    "CARGO_MANIFEST_DIR": str(Path.cwd() / "hosts/gpu"),
    "MECH_INLINE_OWNER_RECORDS": "12",
}
def run(name, args):
    (out / (name + ".command")).write_text(shlex.join(args) + "\n")
    start = time.monotonic()
    log = out / (name + ".log")
    with log.open("wb") as stream:
        result = subprocess.run(args, env=env, stdout=stream, stderr=subprocess.STDOUT)
    print(name, result.returncode, round(time.monotonic() - start, 3), flush=True)
    if result.returncode:
        print(log.read_text()[-4700:], flush=True)
        sys.exit(result.returncode)
if "use-compiler" not in sys.argv:
    args = shlex.split((previous / "gpu.command").read_text())
    args.remove("-Zno-parallel-backend")
    args[args.index("opt-level=2")] = "opt-level=1"
    args[-1] = str(out / "libmech_gpu.rlib")
    run("gpu", args)
    args = shlex.split((previous / "frontier.command").read_text())
    args = [("mech_gpu=" + str(out / "libmech_gpu.rlib") if a.startswith("mech_gpu=") else a)
            for a in args]
    args[-1] = str(out / "frontier")
    run("frontier", args)
for level in (6, 12):
    d = out / f"level{level}"
    d.mkdir(exist_ok=True)
    args = shlex.split((previous / f"level{level}.command").read_text())
    args[0] = str(out / "frontier")
    args[-2] = str(d)
    run(f"level{level}", args)
    print(f"level{level} object matches:", (d / "diagnostic.o").read_bytes() ==
          (previous / f"level{level}" / "diagnostic.o").read_bytes(), flush=True)
