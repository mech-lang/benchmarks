"""Reproduce host comparisons from frozen raw files in a new temporary directory."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
TRIALS = ("check24", "check24b", "check24c", "check24e", "check24f", "check24g")
CONTROL = "check23d"


def same(a, b):
    if a != b:
        raise ValueError((a, b))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(label):
    d = HERE / label
    pin = json.loads((d / "pin.json").read_text())["v3"]
    identity = json.loads((d / "identity.json").read_text())
    manifest = json.loads((d / "manifest.json").read_text())
    same(pin["identity"], digest(d / "identity.json"))
    same(pin["archive"], identity["archive"])
    same(pin["archive"], manifest["archive_sha256"])
    same(pin["worker"], identity["worker"])
    same(pin["compiler"], manifest["compiler_sha256"])
    inputs = manifest["inputs"]
    fixed = {k: inputs[k] for k in ("program.o", "entry_6.o", "allocator.o")}
    fixed.update({Path(k).name: v for k, v in identity["inputs"].items()
                  if k.endswith((".o", "paired.c", "libdeflate.h"))})
    fixed.update({k: pin[k] for k in ("shared", "compiler", "cc", "machine", "os", "rust", "sources")})
    return fixed, inputs["libmech_gpu.rlib"], inputs["lib.rs"], manifest["files_sha256"]["include/mechdeflate.h"]


def patch_lines(label):
    # All test hunks in these patches are in tests.rs or named test modules.
    counters = {kind: [0, 0] for kind in ("codegen", "runtime", "wrapper", "source", "tests")}
    for line in (HERE / label / "changes.patch").read_text().splitlines():
        if line.startswith("diff --git"):
            path = line.split()[2][2:]
            if path.startswith("src/cli/commands/build_compact/library"):
                component = "wrapper"
            elif path.endswith(".mec"):
                component = "source"
            elif path.endswith("/tests.rs"):
                component = "tests"
            elif path.startswith(("hosts/gpu/src/native_artifact/compact_runtime/",
                                  "hosts/gpu/src/native_artifact/program/compact_invocation/",
                                  "hosts/gpu/src/native_artifact/work/",
                                  "src/engine/src/resident/")):
                component = "runtime"
            else:
                raise ValueError(path)
        elif line.startswith("@@ "):
            kind = "tests" if line.endswith((" mod tests {", " mod native_library_work_tests {")) else component
        elif line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
            counters[kind][int(line.startswith("-"))] += 1
    return ["+%d/-%d" % tuple(pair) for pair in counters.values()]


def replay(label, temp):
    path = HERE / label
    folder = temp / label
    folder.mkdir()
    (folder / "raw.txt").write_bytes((path / "m1/raw.txt").read_bytes())
    same((path / "m1/stderr.txt").stat().st_size, 0)
    run = subprocess.run([sys.executable, "-B", "check.py", "replay", path / "pin.json",
                          "--output", folder], cwd=HERE, stdout=subprocess.DEVNULL)
    if run.returncode not in (0, 1):
        raise RuntimeError(label)
    same(digest(folder / "ledger.csv"), digest(path / "m1/ledger.csv"))


def scores(label, rows):
    selected = [r for r in rows if r["build"] == label and r["group"] == "fixtures"]
    same(len(selected), 324)
    totals = [sum(r[col] == "True" for r in selected) for col in ("pass", "paired_pass")]
    joint = sum(r["pass"] == r["paired_pass"] == "True" for r in selected)
    small = [r for r in selected if r["policy"] == "reuse" and
             int(r["input_bytes"]) <= (8 if r["level"] == "6" else 7)]
    same(len(small), 9)
    stats = [median(float(r[k]) for r in small)
             for k in ("mech_ns", "mech_cpu_ns", "c_ns", "c_cpu_ns")]
    return [*totals, joint, *stats]


def main():
    builds = {label: build(label) for label in (CONTROL, *TRIALS)}
    for label, row in builds.items():
        same(row[0], builds[CONTROL][0])
    for label in ("check24", "check24b"):
        same(builds[label][2:], builds[CONTROL][2:])
    for label in ("check24c", "check24e"):
        same(builds[label][1], builds[CONTROL][1])
    same(builds["check24f"][2:], builds["check24g"][2:])
    with tempfile.TemporaryDirectory() as root:
        temp = Path(root)
        for label in builds:
            replay(label, temp)
        for script, folder in (("compare17.py", "results24f"), ("paired_rounds.py", "rounds24f")):
            subprocess.run([sys.executable, "-B", script, temp / folder, CONTROL, *TRIALS],
                           cwd=HERE, check=True, stdout=subprocess.DEVNULL)
            for path in (temp / folder).glob("*.csv"):
                same(digest(path), digest(HERE / folder / path.name))
    with (HERE / "rounds24f/paired.csv").open() as f:
        rows = list(csv.DictReader(f))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["build", "original", "paired", "both", "short_mech_ns", "short_mech_cpu_ns",
                     "short_c_ns", "short_c_cpu_ns", "codegen", "runtime", "wrapper", "source", "tests"])
    for label in (CONTROL, *TRIALS):
        writer.writerow([label, *scores(label, rows), *patch_lines(label)])


if __name__ == "__main__":
    main()
