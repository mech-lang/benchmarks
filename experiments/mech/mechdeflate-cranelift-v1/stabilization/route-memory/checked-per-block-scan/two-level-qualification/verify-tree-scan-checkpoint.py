"""Assert the reviewed starting frontier using its sealed native reports."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
COMMIT = "52fa386db26354cb2ec1e73f4097d122534ad02c"
TREE = "a5f98838cc2f2ba759eca2b59f6da71d61c07a10"
MARKER = "[Checked admission inventory] "


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


def identity(receipt):
    require(receipt == [COMMIT, TREE], "tree/scan checkpoint compiler commit or tree differs")


def inventory(text):
    rows = [json.loads(line.removeprefix(MARKER)) for line in text.splitlines()
            if line.startswith(MARKER)]
    require(len(rows) == 1, "expected one checked admission inventory")
    return rows[0]


def consumed(tables, key):
    return [row for row in tables[key] if row.get("consumed")]


def refusal(stderr, code, module, first):
    report = inventory(stderr)
    tables = report["nested_byte_tables"]
    errors = [line for line in stderr.splitlines() if line.startswith("Error: ")]
    require(code == 1 and tables["first_outstanding"] == first and len(errors) == 1
            and "InvalidPlan" in errors[0] and first["reason"] in errors[0]
            and f"compiling checked compact library module {module}:" in errors[0],
            f"{module}: checked refusal, origin or reason differs")
    return report


def expected_inventory(name):
    branch = "first-production-replay" if name == "tree" else "production-replay"
    return inventory(gzip.decompress((HERE / branch / f"{name}.stderr.gz").read_bytes()).decode())


def verify_refusal(stage, case, module):
    expected = expected_inventory(case)
    expected_tables = expected["nested_byte_tables"]
    first = expected_tables["first_outstanding"]
    current = refusal((stage / f"{case}.stderr").read_text(),
                      int((stage / f"{case}.exit").read_text()), module, first)
    require(not (stage / case).exists(), f"{case}: refusal emitted a package")
    expected_loop, = (loop for loop in expected["loops"] if loop["header"] == first["site"])
    actual_loop, = (loop for loop in current["loops"] if loop["header"] == first["site"])
    require(actual_loop == expected_loop, f"{case}: lowered Tail fingerprint differs")
    tables = current["nested_byte_tables"]
    for key in ("regions", "reductions", "repeat_scans", "tallies", "phases", "phase_gathers", "phase_sorts"):
        require(consumed(tables, key) == consumed(expected_tables, key),
                f"{case}: consumed {key} differ")
    require(tables["scanned_cursors"] == expected_tables["scanned_cursors"]
            and tables["whole_entry"] == expected_tables["whole_entry"],
            f"{case}: scan premises or checked selection differ")
    print(f"{case}: verified {first['backedge']} and consumed proofs")


def receipt(path):
    parts = path.read_text().strip().split(maxsplit=1)
    require(len(parts) == 2 and re.fullmatch(r"[0-9a-f]{64}", parts[0]),
            f"{path.name}: invalid SHA-256 receipt")
    return parts[0], Path(parts[1])


def file_sha256(path):
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_witness_binding(compiler, archive, report, manifest):
    require(manifest.get("compiler_sha256") == compiler,
            "alphabet manifest compiler digest differs")
    files = manifest.get("files_sha256", {})
    require(files.get("lib/libalphabet_phase_witness.a") == archive,
            "alphabet manifest archive digest differs")
    require(files.get("checked-compiler-report.json") == sha256(report).hexdigest(),
            "alphabet manifest report digest differs")


def verify_witness(stage, retained_archive=None):
    require(int((stage / "alphabet.exit").read_text()) == 0, "alphabet did not emit")
    require((stage / "alphabet-consumer.log").read_text().strip()
            == "Alphabet witness returned 0 for empty input and 3 for nonempty input",
            "alphabet outside C11 result differs")
    compiler, _ = receipt(stage / "compiler.sha256")
    archive, recorded_path = receipt(stage / "alphabet-archive.sha256")
    report = (stage / "alphabet-report.json").read_bytes()
    manifest = json.loads((stage / "alphabet-manifest.json").read_bytes())
    verify_witness_binding(compiler, archive, report, manifest)
    if retained_archive is None and recorded_path.is_file():
        retained_archive = recorded_path
    if retained_archive is not None:
        require(file_sha256(retained_archive) == archive, "alphabet retained archive digest differs")
    old = gzip.decompress((HERE / "alphabet-witness/alphabet-report.json.gz").read_bytes())
    before = json.loads(old)["checked_admission_inventory"]["nested_byte_tables"]
    after = json.loads(report)[
        "checked_admission_inventory"]["nested_byte_tables"]
    require(after["first_outstanding"] is None
            and consumed(after, "phases") == consumed(before, "phases")
            and after["whole_entry"] == before["whole_entry"],
            "alphabet visit, initialized rows or selected ownership and work proof differ")
    print("alphabet: verified manifest binding, selected code, three visits and outside C11 result")


def cli_identity(digest):
    expected, _ = receipt(HERE / "tree-scan-start/compiler.sha256")
    require(digest == expected, "tree/scan checkpoint CLI digest differs")


def verify_negatives():
    def rejects(fn):
        try:
            fn()
        except SystemExit:
            return
        raise SystemExit("altered tree/scan checkpoint observation was accepted")

    rejects(lambda: identity(["0" * 40, TREE]))
    rejects(lambda: identity([COMMIT, "0" * 40]))
    sealed = expected_inventory("level12")
    first = sealed["nested_byte_tables"]["first_outstanding"]
    stderr = gzip.decompress((HERE / "production-replay/level12.stderr.gz").read_bytes()).decode()
    refusal(stderr, 1, "mechdeflate", first)
    altered = "\n".join(
        "Error: compiling checked compact library module mechdeflate: InvalidPlan unrelated failure"
        if line.startswith("Error: ") else line for line in stderr.splitlines()
    )
    rejects(lambda: refusal(altered, 1, "mechdeflate", first))
    rejects(lambda: cli_identity("0" * 64))
    print("Rejected wrong commit, wrong tree, wrong CLI digest and wrong CLI reason with exit 1")
    stage = HERE / "tree-scan-start"
    compiler, _ = receipt(stage / "compiler.sha256")
    archive, _ = receipt(stage / "alphabet-archive.sha256")
    report = (stage / "alphabet-report.json").read_bytes()
    manifest = json.loads((stage / "alphabet-manifest.json").read_bytes())
    verify_witness_binding(compiler, archive, report, manifest)
    rejects(lambda: verify_witness_binding("0" * 64, archive, report, manifest))
    rejects(lambda: verify_witness_binding(compiler, "0" * 64, report, manifest))
    rejects(lambda: verify_witness_binding(compiler, archive, report + b"\n", manifest))
    print("Rejected altered alphabet compiler, archive and report")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path)
    parser.add_argument("--fresh", type=Path)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--negative-checks", action="store_true")
    args = parser.parse_args()
    if args.checkout:
        pinned = subprocess.check_output(
            ["git", "-C", str(args.checkout), "rev-parse", "HEAD", "HEAD^{tree}"], text=True)
        identity(pinned.split())
    if args.compiler:
        cli_identity(file_sha256(args.compiler))
    if args.fresh:
        cli_identity(receipt(args.fresh / "compiler.sha256")[0])
        identity((args.fresh / "compiler.revision").read_text().split())
        for case, module in (("level6", "mechdeflate_level6"), ("level12", "mechdeflate"),
                             ("tree", "huffman_tree_frontier"), ("combined", "mechdeflate")):
            verify_refusal(args.fresh, case, module)
        verify_witness(args.fresh)
    if args.negative_checks:
        verify_negatives()


if __name__ == "__main__":
    main()
