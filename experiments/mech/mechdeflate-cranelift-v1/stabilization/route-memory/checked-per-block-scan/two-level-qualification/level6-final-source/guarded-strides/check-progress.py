"""Check local progress and window certificates on the final Level 6 module."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def inventory(log):
    prefix = "[Checked admission inventory] "
    [row] = [json.loads(line[len(prefix):]) for line in log.splitlines() if line.startswith(prefix)]
    return row["nested_byte_tables"]


def facts(tables):
    actions = tables["writer_action_coverage"]
    windows = {site: row["bound"]["Window"] for site, row in actions["current_rows"].items()
               if "Window" in (row.get("bound") or {})}
    strides = actions["strides"]
    words = tables["writer_resources"].get("word_scans", {})
    return {
        "covered": actions["covered"],
        "missing": len(actions["uncovered"]),
        "missing_loops": len(tables["writer_scope_coverage"]["uncovered"]),
        "window_sites": list(map(int, windows)),
        "width_checked": sum(w["width_guard"] is not None for w in windows.values()),
        "strides": {key: proof["active"] for key, proof in strides.items()},
        "word_scans": {root: proof["width"] for root, proof in words.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--words", action="store_true")
    args = parser.parse_args()
    library = args.checkout.resolve() / "libraries/mechdeflate"
    data = subprocess.check_output([sys.executable, "-B", library / "assemble-level6.py"])
    assert hashlib.sha256(data).hexdigest() == "56feac0525abe9592d2a9a735880598c816ecfdd15f2d304ccdcc13e799229c2"
    source = data.decode()
    cases = {
        "original": None,
        "short-prefix": ("stored := ((length <= 31u64)?", "stored := ((length <= 6u64)?"),
        "short-word": ("((available >= 8u64)? | true => ((at <= available - 8u64)?",
                       "((available >= 7u64)? | true => ((at <= available - 8u64)?"),
        "zero-stride": ("level6-literal-band(input, bits/wrapping-add(position, 8u64), stop, band)",
                        "level6-literal-band(input, bits/wrapping-add(position, 0u64), stop, band)"),
    }
    if args.words:
        cases.update({
            "short-remainder": ("whole := remaining >= 8u64", "whole := remaining >= 7u64"),
            "skip-tail-byte": ("level6-reference-repeated-tail(input, symbol, position + 1u64, length)",
                               "level6-reference-repeated-tail(input, symbol, position + 2u64, length)"),
            "restart-tail": ("level6-reference-repeated-tail(input, bits/and(word, 255u64), position, length)",
                             "level6-reference-repeated-tail(input, bits/and(word, 255u64), 0u64, length)"),
        })
    root = args.output.resolve()
    root.mkdir()
    results = {}
    for name, edit in cases.items():
        case = root / name
        case.mkdir()
        path = case / "mechdeflate_level6.mec"
        if edit is not None:
            assert source.count(edit[0]) == 1
        path.write_text(source.replace(*edit) if edit else source)
        command = [
            args.compiler.resolve(), "--no-config", "build", path, "--backend", "cranelift",
            "--emit", "compact-library", "--compiler-config", library / "level6.mcfg",
            "--native-compile-limits", library / "level6-native-compile-limits.json",
            "--out", case / "package",
        ]
        result = subprocess.run(command, capture_output=True)
        (case / "exit").write_text(f"{result.returncode}\n")
        (case / "stderr.gz").write_bytes(gzip.compress(result.stderr, mtime=0))
        if result.returncode:
            assert not (case / "package").exists()
            tables = inventory(result.stderr.decode())
        else:
            report = json.loads((case / "package/checked-compiler-report.json").read_bytes())
            tables = report["checked_admission_inventory"]["nested_byte_tables"]
        row = facts(tables)
        row["source_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        results[name] = row
        print(name, row["covered"], row["missing_loops"], len(row["window_sites"]),
              row["width_checked"], len(row["strides"]), row["word_scans"], flush=True)
        (root / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    control = results["original"]
    assert 50 in control["window_sites"] and 50 not in results["short-prefix"]["window_sites"]
    assert control["width_checked"] > results["short-word"]["width_checked"]
    assert control["strides"]["29"] == 64 and "29" not in results["zero-stride"]["strides"]
    if args.words:
        assert control["word_scans"] == {"13": 8}
        for case in ("short-remainder", "skip-tail-byte", "restart-tail"):
            assert not results[case]["word_scans"], case


if __name__ == "__main__":
    main()
