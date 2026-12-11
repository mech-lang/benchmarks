"""Exercise the admission proof, independently of the eventual package outcome."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


def inventory(log):
    marker = "[Checked admission inventory] "
    reports = [json.loads(line[len(marker):]) for line in log.splitlines() if line.startswith(marker)]
    if len(reports) != 1:
        raise ValueError(f"Expected one admission report, got {len(reports)}")
    return reports[0]["nested_byte_tables"]


def counts(tables):
    writer = tables.get("writer_resources", {})
    screens = list(writer.get("screening", {}).values())
    tiles = [row["tile"] for row in screens if "tile" in row]
    short = list(writer.get("short_samples", {}).values())
    stages = tables.get("writer_action_coverage", {}).get("computed_actions", {})
    return {
        "tiles": [{"step": tile["step"], "offsets": sorted(map(int, tile["reads"]))} for tile in tiles],
        "skipped_prefilters": sum(row.get("inactive_prefilter") is not None for row in short),
        "computed_complete_rows": sum(item["Collection"]["stage"] == "Finish" for item in stages.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    library = args.checkout.resolve() / "libraries/mechdeflate"
    source = subprocess.check_output([sys.executable, "-B", library / "assemble-level6.py"])
    assert sha256(source).hexdigest() == "56feac0525abe9592d2a9a735880598c816ecfdd15f2d304ccdcc13e799229c2"
    original = source.decode()
    cases = {
        "original": None,
        "overshoot": ("d := word-readable(input, bits/wrapping-add(at, 24u64))",
                      "d := word-readable(input, bits/wrapping-add(at, 25u64))"),
        "off-grid": ("level6-sample-low-half(input, bits/wrapping-add(at, 32u64), end)",
                     "level6-sample-low-half(input, bits/wrapping-add(at, 31u64), end)"),
        "wrong-end": ("level6-sample-low-half(input, position, bits/wrapping-add(position, 512u64))",
                      "level6-sample-low-half(input, position, bits/wrapping-add(position, 513u64))"),
        "opened-short-arm": ("reject := ((count == 512u64 && minimum > 128u64)?",
                             "reject := ((count <= 512u64 && minimum > 128u64)?"),
        "filtered-push": ("offsets := [level6-offset-bits(i, words) | i <- 0u64..=29u64]",
                          "offsets := [level6-offset-bits(i, words) | i <- 0u64..=29u64, i < 29u64]"),
    }
    out = args.output.resolve()
    out.mkdir()
    results = {}
    for name, edit in cases.items():
        program = original
        if edit is not None:
            before, after = edit
            assert original.count(before) == (2 if name == "filtered-push" else 1)
            program = original.replace(before, after)
        case = out / name
        case.mkdir()
        path = case / "mechdeflate_level6.mec"
        path.write_text(program)
        result = subprocess.run([
            args.compiler.resolve(), "--no-config", "build", path, "--backend", "cranelift",
            "--emit", "compact-library", "--compiler-config", library / "level6.mcfg",
            "--native-compile-limits", library / "level6-native-compile-limits.json",
            "--out", case / "package",
        ], capture_output=True)
        (case / "stderr.gz").write_bytes(gzip.compress(result.stderr, mtime=0))
        (case / "exit").write_text(f"{result.returncode}\n")
        if result.returncode:
            assert not (case / "package").exists()
            tables = inventory(result.stderr.decode())
        else:
            report = json.loads((case / "package/checked-compiler-report.json").read_bytes())
            tables = report["checked_admission_inventory"]["nested_byte_tables"]
        row = counts(tables)
        results[name] = {"source_sha256": sha256(path.read_bytes()).hexdigest(), **row}
        print(name, len(row["tiles"]), row["skipped_prefilters"], row["computed_complete_rows"], flush=True)
        (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    base = results["original"]
    assert base["tiles"] == [{"step": 32, "offsets": list(range(1, 33))}]
    for name in ("overshoot", "off-grid", "wrong-end"):
        assert not results[name]["tiles"], name
    assert base["skipped_prefilters"] == 1 and results["opened-short-arm"]["skipped_prefilters"] == 0
    assert results["filtered-push"]["computed_complete_rows"] < base["computed_complete_rows"]


if __name__ == "__main__":
    main()
