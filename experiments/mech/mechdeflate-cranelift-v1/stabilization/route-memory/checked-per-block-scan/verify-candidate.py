"""Verify the checked-admission record or a checkout before rebuilding."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

RECEIPT = Path(__file__).resolve().parent / "candidate"


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_identity(commit, tree, pins):
    require(commit == pins["compiler_commit"], "compiler commit differs from the candidate pin")
    require(tree == pins["compiler_tree"], "compiler tree differs from the candidate pin")


def git(checkout, *args):
    return subprocess.check_output(["git", "-C", str(checkout), *args], text=True).strip()


def verify_checkout(checkout, pins):
    verify_identity(git(checkout, "rev-parse", "HEAD"), git(checkout, "rev-parse", "HEAD^{tree}"), pins)
    require(not git(checkout, "status", "--porcelain", "--untracked-files=all"), "compiler checkout is dirty")
    for key in ("level12_inputs_sha256", "level6_inputs_sha256"):
        for relative, expected in pins[key].items():
            require(sha(checkout / relative) == expected, f"compiler input digest differs for {relative}")


def verify_receipt(receipt, pins):
    verify_identity(*(receipt / "compiler-revision.txt").read_text().split(), pins)
    limits = RECEIPT.parent / "level6" / "native-compile-limits.json"
    require(sha(limits) == pins["level6_compile_limits_sha256"], "Level 6 compile limits differ")
    for name, expected in pins["evidence_sha256"].items():
        require(sha(receipt / name) == expected, f"evidence digest differs for {name}")
    before = gzip.decompress((receipt / "before.stderr.gz").read_bytes())
    oid = hashlib.sha1(f"blob {len(before)}\0".encode() + before).hexdigest()
    require(oid == pins["before_git_blob"], "before record differs from the sealed v8 Git blob")
    for level, edge in [(12, [476, 475]), (6, [778, 777])]:
        report = json.loads(gzip.decompress((receipt / f"level-{level}-report.json.gz").read_bytes()))
        tables = report["checked_admission_inventory"]["nested_byte_tables"]
        require((receipt / f"level-{level}.exit").read_text().strip() == "1", f"unexpected Level {level} exit")
        require(tables["first_outstanding"]["backedge"] == edge, f"unexpected Level {level} refusal")
        require(tables["whole_entry"]["selected_code"] == "not reached", f"unexpected Level {level} selection")
        if level == 12:
            sampler, = [row for row in tables["regions"] if row["iteration"] == 12]
            reducer, = [row for row in tables["reductions"] if row["iteration"] == 13]
            require(sampler["consumed"] and reducer["consumed"], "Level 12 local proofs were not consumed")
            require(sampler["proof"]["downstream"]["consuming_read_sites"] == [435], "Level 12 sampler read must be exactly [435]")
    tests = gzip.decompress((receipt / "focused-jit.log.gz").read_bytes()).decode()
    require("11 passed; 0 failed" in tests, "focused planner or JIT result differs")
    for form in ("source", "decoded"):
        for case, value in {"empty": 0, "repeated": 1, "alternating": 2, "all-byte-values": 256, "mixed": 3}.items():
            require(f"counter JIT {form}/{case} = {value}\n" in tests, f"missing counter result for {form}/{case}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkout", type=Path)
    parser.add_argument("--assembled-level6", type=Path)
    parser.add_argument("--receipt", type=Path, default=RECEIPT)
    args = parser.parse_args()
    pins = json.loads((RECEIPT / "pins.json").read_bytes())
    verify_receipt(args.receipt, pins)
    if args.checkout:
        verify_checkout(args.checkout, pins)
    if args.assembled_level6:
        require(
            sha(args.assembled_level6) == pins["level6_assembled_source_sha256"],
            "assembled Level 6 source differs",
        )
    print("Candidate pins, checked refusals, exact sampler read and focused observations verified")


if __name__ == "__main__":
    main()
