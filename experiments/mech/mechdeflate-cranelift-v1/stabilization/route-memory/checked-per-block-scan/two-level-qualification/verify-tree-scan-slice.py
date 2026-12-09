"""Verify a new M1 replay against the receipts for one published compiler slice."""

import argparse
import gzip
import json
from pathlib import Path
import runpy

checkpoint = runpy.run_path(str(Path(__file__).with_name("verify-tree-scan-checkpoint.py")))
inventory = checkpoint["inventory"]
refusal = checkpoint["refusal"]
require = checkpoint["require"]
verify_witness = checkpoint["verify_witness"]

CASES = (
    ("level6", "mechdeflate_level6"),
    ("level12", "mechdeflate"),
    ("combined", "mechdeflate"),
    ("tree", "huffman_tree_frontier"),
)


def hashes(path):
    return [line.split()[0] for line in path.read_text().splitlines()]


def verify(stage, sealed):
    require((stage / "compiler.revision").read_bytes()
            == (sealed / "compiler.revision").read_bytes(), "compiler commit or tree differs")
    require(hashes(stage / "compiler.sha256") == hashes(sealed / "compiler.sha256"),
            "standard compiler executable differs")
    for case, module in CASES:
        expected = inventory(gzip.decompress((sealed / f"{case}.stderr.gz").read_bytes()).decode())
        first = expected["nested_byte_tables"]["first_outstanding"]
        actual = refusal((stage / f"{case}.stderr").read_text(),
                         int((stage / f"{case}.exit").read_text()), module, first)
        require(not (stage / case).exists(), f"{case}: refusal emitted a package")
        require(actual == expected, f"{case}: checked inventory differs")
        require((stage / f"{case}.stdout").read_bytes() == (sealed / f"{case}.stdout").read_bytes(),
                f"{case}: standard output differs")
        if case != "combined":
            require(hashes(stage / f"{case}.inputs.sha256")
                    == hashes(sealed / f"{case}.inputs.sha256"), f"{case}: input hashes differ")
        print(f"{case}: verified {first['backedge']} and exact checked inventory")
    verify_witness(stage)
    require(hashes(stage / "alphabet.inputs.sha256") == hashes(sealed / "alphabet.inputs.sha256"),
            "alphabet inputs differ")
    report = json.loads((stage / "alphabet-report.json").read_bytes())
    expected_report = json.loads((sealed / "alphabet-report.json").read_bytes())
    require(report["checked_admission_inventory"] == expected_report["checked_admission_inventory"],
            "alphabet checked inventory differs")


def verify_scan_work(stage, sealed):
    expected = inventory(gzip.decompress((sealed / "scan.stderr.gz").read_bytes()).decode())
    tables = expected["nested_byte_tables"]
    first = tables["first_outstanding"]
    require(first["reason"] == "checked packed-skip scan requires whole-entry work and heap ownership",
            "reduced driver did not isolate the scan work gate")
    expected_scan, = (step for step in tables["scanned_cursors"].values() if step["header"] == first["site"])
    require(expected_scan["production"]["entry_premises_discharged"],
            "reduced driver did not retain the production entry premises")
    actual = refusal((stage / "scan.stderr").read_text(),
                     int((stage / "scan.exit").read_text()), "scan_work", first)
    require(actual == expected and not (stage / "package").exists(),
            "reduced scan work frontier differs")
    require(hashes(stage / "inputs.sha256") == hashes(sealed / "inputs.sha256"),
            "reduced scan work inputs differ")
    require(hashes(stage / "compiler.sha256") == hashes(sealed / "compiler.sha256"),
            "reduced scan work executable differs")
    print(f"reduced scan: verified {first['backedge']} with entry premises discharged")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("fresh", type=Path)
    cli.add_argument("sealed", type=Path)
    cli.add_argument("--scan-work", type=Path)
    args = cli.parse_args()
    verify(args.fresh, args.sealed)
    if args.scan_work:
        verify_scan_work(args.scan_work, args.sealed / "scan-work")


if __name__ == "__main__":
    main()
