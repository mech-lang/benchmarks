"""Run the optimized, checked Apple CPU comparisons sequentially."""
import argparse
import subprocess
import sys
from pathlib import Path

from nbody_report import STUDY
from run import ROOT
from scorecard import generate


def commands(mech, cfal, out, full):
    drivers = mech / "target/release/examples"
    fused = drivers / "fused_qualification"
    compact = drivers / "polybench_qualification"

    def run(file, script, driver, *args):
        return [sys.executable, ROOT / script, "--driver", driver, "--cfal", cfal,
                "--output", out / file, *args]

    yield run("array-control.json", "fused.py", fused, "--schedule", "auto",
              "--threads", "1", "--profile", "strict", "--samples", "35")
    yield run("array-1k-3.json", "multicore.py", fused, "--schedule", "auto",
              "--threads", "4", "--scale", "1000", "3", "--samples", "35")
    yield run("optimized-compact.json", "compact.py", compact, "--mech", mech)
    yield run("array-attention.json", "packed.py", fused)
    if full:
        for n, steps in STUDY.items():
            yield run(f"array-{n}.json", "multicore.py", fused, "--threads", "4",
                      "--schedule", "auto", "--scale", str(n), str(steps))
        yield run("array-attention-full.json", "packed.py", fused, "--full", "--samples", "2")
        yield run("grid-full.json", "grid.py", compact, "--mech", mech, "A", "B")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mech", type=Path, required=True)
    parser.add_argument("--cfal", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--full", action="store_true",
                        help="also time full N-body, FP32 Attention and MultiGrid A/B")
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    for command in commands(args.mech.resolve(), args.cfal.resolve(), out, args.full):
        subprocess.run(command, check=True)
        generate(out)


if __name__ == "__main__":
    main()
