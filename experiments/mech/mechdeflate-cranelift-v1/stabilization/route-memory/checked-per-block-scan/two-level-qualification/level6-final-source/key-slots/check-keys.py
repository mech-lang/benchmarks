"""Check counter slots, codeword widths and disjoint packed header searches."""
import argparse
import gzip
import hashlib
import json
import subprocess
from pathlib import Path
import runpy


def facts(actions):
    tables = actions["alphabets"]
    return {
        "assignments": sorted(map(int, tables["assignments"])),
        "headers": sorted(map(int, tables["tables"]["headers"])),
        "missing_writes": sorted(r["site"] for r in actions["uncovered"]
                                 if r["operation"] == "MatrixIndexedReplace" and
                                 r["scope"] in (463, 481, 505, 568, 586, 610)),
    }


def read_headers(case):
    with gzip.open(case / "stderr.gz", "rt") as log:
        reports = [json.loads(line.split("] ", 1)[1]) for line in log
                   if line.startswith("[Checked admission inventory] ")]
    [report] = reports
    return report["nested_byte_tables"]["huffman_header_runs"]


def stalled_run(args):
    # This shared body is checked before the full writer inventory exists.
    # Require the exact header reason for each previously certified run.
    output = args.output.resolve()
    original = output / "original"
    case = output / "stalled-run"
    library = args.checkout.resolve() / "libraries/mechdeflate"
    source = (original / "mechdeflate_level6.mec").read_text()
    before = "block-packed-header-run-end(codes, literals, number, width, start + 1u64)"
    assert source.count(before) == 1
    damaged = source.replace(before, before.replace("1u64", "0u64")).encode()
    path = case / "mechdeflate_level6.mec"
    case.mkdir()
    path.write_bytes(damaged)
    process = subprocess.run([
        args.compiler.resolve(), "--no-config", "build", path, "--backend", "cranelift",
        "--emit", "compact-library", "--compiler-config", library / "level6.mcfg",
        "--native-compile-limits", library / "level6-native-compile-limits.json",
        "--out", case / "package",
    ], capture_output=True)
    (case / "exit").write_text(f"{process.returncode}\n")
    (case / "stderr.gz").write_bytes(gzip.compress(process.stderr, mtime=0))
    verify_stalled(output)


def verify_stalled(output):
    case = output / "stalled-run"
    assert (case / "exit").read_text().strip() == "1" and not (case / "package").exists()
    expected = read_headers(output / "original")
    damaged = read_headers(case)
    assert len(expected) == 7 and all(row["status"] == "certified" for row in expected)
    assert [row["iteration"] for row in damaged] == [row["iteration"] for row in expected]
    reason = "checked header runs require bounded run, token and row transport"
    assert all(row["status"] == "refused" and row["reason"] == reason for row in damaged)
    path = output / "results.json"
    summary = json.loads(path.read_bytes())
    summary["stalled-run"] = {
        "source_sha256": hashlib.sha256((case / "mechdeflate_level6.mec").read_bytes()).hexdigest(),
        "refused": [row["iteration"] for row in damaged],
        "reason": reason,
    }
    print("stalled-run", summary["stalled-run"])
    path.write_text(json.dumps(summary, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "counter-overshoot": ("counters := huff-set32(next-code, width, code + 1u32)",
                              "counters := huff-set32(next-code, width + 1u64, code + 1u32)"),
        "clobbered-width": ("level6-short-reverse-bits(bt-word32(code)), 64u64 - width",
                            "level6-short-reverse-bits(bt-word32(code)), 32u64 - width"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert len(original["assignments"]) == 6 and not original["missing_writes"]
    assert len(original["headers"]) == 2
    for name in ("counter-overshoot", "clobbered-width"):
        assert not results[name]["assignments"]
        assert not results[name]["headers"]
        assert results[name]["missing_writes"]
    stalled_run(args)


if __name__ == "__main__":
    main()
