"""Check positive and negative facts on the current production writer route."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def run_cases(args, changes, facts):
    library = args.checkout.resolve() / "libraries/mechdeflate"
    data = subprocess.check_output([sys.executable, "-B", library / "assemble-level6.py"])
    assert hashlib.sha256(data).hexdigest() == "56feac0525abe9592d2a9a735880598c816ecfdd15f2d304ccdcc13e799229c2"
    source = data.decode()
    root = args.output.resolve()
    root.mkdir()
    results = {}
    for name, change in {"original": None, **changes}.items():
        case = root / name
        case.mkdir()
        path = case / "mechdeflate_level6.mec"
        if change:
            before, after = change
            assert source.count(before) == 1, before
            path.write_text(source.replace(before, after))
        else:
            path.write_bytes(data)
        result = subprocess.run([
            args.compiler.resolve(), "--no-config", "build", path, "--backend", "cranelift",
            "--emit", "compact-library", "--compiler-config", library / "level6.mcfg",
            "--native-compile-limits", library / "level6-native-compile-limits.json",
            "--out", case / "package",
        ], capture_output=True)
        (case / "exit").write_text(f"{result.returncode}\n")
        (case / "stderr.gz").write_bytes(gzip.compress(result.stderr, mtime=0))
        if result.returncode:
            assert not (case / "package").exists()
            prefix = "[Checked admission inventory] "
            [inventory] = [json.loads(line[len(prefix):]) for line in result.stderr.decode().splitlines()
                           if line.startswith(prefix)]
        else:
            report = json.loads((case / "package/checked-compiler-report.json").read_bytes())
            inventory = report["checked_admission_inventory"]
        tables = inventory["nested_byte_tables"]
        actions = tables["writer_action_coverage"]
        row = facts(actions)
        print(name, row, flush=True)
        results[name] = {**row,
                         "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                         "covered": actions["covered"],
                         "missing": len(actions["uncovered"]),
                         "missing_loops": len(tables["writer_scope_coverage"]["uncovered"])}
        (root / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


def windows(args):
    def facts(actions):
        return {
            "tiles": {k: [v["width"], v["loan"]["minimum"]] for k, v in actions["tiles"].items()},
            "borrowed": sum("BorrowedWindow" in (v.get("bound") or {}) for v in actions["current_rows"].values()),
        }
    changes = {
        "short-entry": ("length >= 41472u64? | true => level6-find-stored-island",
                         "length >= 511u64? | true => level6-find-stored-island"),
        "wrong-parent": ("transition := (sparse-admitted?", "transition := (!sparse-admitted?"),
        "offset-overrun": ("candidate <= 64u64)? | true => word-readable(input, candidate)",
                           "candidate <= 505u64)? | true => word-readable(input, candidate)"),
    }
    result = run_cases(args, changes, facts)
    control = result["original"]
    assert control["tiles"]["205"] == [512, 41472]
    assert control["tiles"]["210"] == [512, 41472]
    assert control["tiles"]["29"] == control["tiles"]["30"] == [512, 4096]
    assert {"205", "210", "237"}.isdisjoint(result["short-entry"]["tiles"])
    assert {"29", "30"}.isdisjoint(result["wrong-parent"]["tiles"])
    assert result["offset-overrun"]["borrowed"] < control["borrowed"]


def groups(args):
    def facts(actions):
        return {
            "groups": {k: v["active"] for k, v in actions["bit_groups"].items()},
            "bisections": sorted(actions["bisections"]),
        }
    changes = {
        "stale-mask": ("step, repeated, rest)", "step, repeated, lanes)"),
        "stalled-cursor": ("step := (rest == 0u64? | true => bits/wrapping-add(at, 8u64)",
                           "step := (rest == 0u64? | true => bits/wrapping-add(at, 0u64)"),
        "stalled-upper": ("next-high := (same? | true => high | false => midpoint)",
                          "next-high := (same? | true => high | false => high)"),
    }
    result = run_cases(args, changes, facts)
    assert result["original"]["groups"]["15"] == 512
    for key in ("stale-mask", "stalled-cursor"):
        assert "15" not in result[key]["groups"]
    assert result["original"]["bisections"]
    assert not result["stalled-upper"]["bisections"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("suite", choices=("windows", "groups"))
    args = parser.parse_args()
    {"windows": windows, "groups": groups}[args.suite](args)


if __name__ == "__main__":
    main()
