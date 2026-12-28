"""Recheck the chart's five-body programs separately from the CFAL experiments."""
import argparse
import json
import platform
import statistics
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from run import ROOT, file_digest

REV = "a3d0430e0d50a1beb522081bde48de44dc024c46"
EXPECTED = b"-0.169075164\n-0.169059907\n"


def copy_source(tmp, name, source):
    data = subprocess.check_output(["git", "-C", ROOT, "show", f"{REV}:programs/{source}"])
    path = tmp / name
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(data)
    return file_digest(path)


def build(tmp, driver, mech):
    names = {"five.mec": "mech/nbody/pairwise-mass-tails/nbody-matrix-pairwise.mec"}
    for f in ["nbody-optimized.fut", "common.fut", "futhark.c"]:
        key = ("stdlib/" if f == "common.fut" else "src/") + f
        names[key] = "futhark/nbody/futhark-nbody-optimized/" + f
    sources = {v: copy_source(tmp, k, v) for k, v in names.items()}
    meta = json.loads(subprocess.check_output(
        [driver, tmp/"five.mec", tmp/"five.o", "fast"]))
    if meta["inputs"] or meta["len"] != 1 or not meta["simd"]:
        raise ValueError("unexpected five-body frame")
    initial = ", ".join(v.hex() for v in meta["state"])
    runtime = (mech / "hosts/gpu/src/fused_f64/runner.c").read_text()
    abi = "void mech_turns(double *,size_t);\nvoid mech_observe(const double *,double *);\n"
    if meta.get("checked"):
        abi = """#include <stdlib.h>
int mech_turns(double *,size_t);
int mech_observe(const double *,double *);
static void verify(int code) { if (code) exit(code); }
#define mech_turns(s,n) verify(mech_turns(s,n))
#define mech_observe(s,o) verify(mech_observe(s,o))
"""
    (tmp/"runner.c").write_text(
        "#include <math.h>\n#include <stddef.h>\n" + abi +
        f"#define OUTPUT_COUNT 1\n#define STATE_COUNT {len(meta['state'])}\n"
        f"static const double initial[STATE_COUNT] = {{{initial}}};\n" + runtime)
    subprocess.run(["cc", "-O3", "runner.c", "five.o", "-lm", "-o", "mech"], cwd=tmp, check=True)
    subprocess.run(["futhark", "c", "--library", "src/nbody-optimized.fut", "-o", "program"],
                   cwd=tmp, check=True)
    subprocess.run(["cc", "-O3", "-I.", "src/futhark.c", "program.c", "-lm", "-o", "futhark"],
                   cwd=tmp, check=True)
    return sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mech", type=Path, required=True)
    parser.add_argument("--driver", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        report = dict(started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                      driver_sha256=file_digest(args.driver), source_revision=REV,
                      sources=build(tmp, args.driver, args.mech), bodies=5, steps=50_000_000,
                      expected=EXPECTED.decode(), warmups=1, timing="process wall seconds")
        times = {"mech": [], "futhark": []}
        for i in range(8):
            for lang in (list(times) if i % 2 == 0 else list(reversed(times))):
                start = time.perf_counter()
                run = subprocess.run([tmp/lang, str(report["steps"])], input=b"",
                                     capture_output=True, check=True, timeout=120)
                elapsed = time.perf_counter() - start
                if run.stdout != EXPECTED:
                    raise ValueError(f"{lang} energy mismatch {run.stdout!r}")
                if i:
                    times[lang].append(elapsed)
        report["samples_seconds"] = times
        report["median_seconds"] = {k: statistics.median(t) for k, t in times.items()}
        report["futhark_relative_to_mech"] = statistics.median(times["mech"]) / statistics.median(times["futhark"])
        print(report["median_seconds"], report["futhark_relative_to_mech"])
        args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
