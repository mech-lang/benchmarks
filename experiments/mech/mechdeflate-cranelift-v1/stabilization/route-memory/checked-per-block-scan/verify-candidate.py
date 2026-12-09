"""Verify the checked-admission record or a checkout before rebuilding."""
import argparse
import copy
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
RECEIPT = ROOT / "candidate"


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


def verify_checkout(checkout, pins, checkpoint=True):
    if checkpoint:
        verify_identity(git(checkout, "rev-parse", "HEAD"), git(checkout, "rev-parse", "HEAD^{tree}"), pins)
    require(not git(checkout, "status", "--porcelain", "--untracked-files=all"), "compiler checkout is dirty")
    for key in ("level12_inputs_sha256", "level6_inputs_sha256"):
        for relative, expected in pins[key].items():
            require(sha(checkout / relative) == expected, f"compiler input digest differs for {relative}")


def verify_refusal(inventory, exit_status, expected, label):
    require(exit_status == 1, f"{label}: expected checked refusal with exit 1")
    tables = inventory["nested_byte_tables"]
    require(tables["first_outstanding"] == expected["first_outstanding"],
            f"{label}: unexpected lowered edge, origin or outstanding obligation")
    loop = next((loop for loop in inventory["loops"]
                 if loop["id"] == expected["iteration"]), None)
    require(loop is not None
            and loop["header"] == expected["first_outstanding"]["site"]
            and loop["canonical_values"]["Tail"] == expected["tail"]
            and expected["first_outstanding"]["backedge"] in loop["backedges"],
            f"{label}: lowered Tail differs from the pinned source function")
    require(tables["whole_entry"]["selected_code"] == "not reached",
            f"{label}: selection result differs")
    samplers = {str(row["iteration"]): row["proof"]["downstream"]["consuming_read_sites"]
                for row in tables["regions"] if row["consumed"]}
    require(samplers == expected["consumed_samplers"], f"{label}: consumed sampler proofs or attributed reads differ")
    reducers = [row["iteration"] for row in tables["reductions"] if row["consumed"]]
    require(reducers == expected["consumed_reductions"], f"{label}: consumed reduction proofs differ")


def verify_fresh(stage, checkpoint, checkout, report_format):
    if checkout is None:
        raise SystemExit("A compiler checkout is required to verify fresh refusals")
    sources = {
        "witness": ROOT / "entry-composition" / "entry_composition.mec",
        "level6": stage / "mechdeflate_level6.mec",
        "level12": checkout / "libraries" / "mechdeflate" / "mechdeflate.mec",
    }
    for name, expected in checkpoint.items():
        label = expected["function"]
        source_lines = sources[name].read_text().splitlines()
        require(source_lines[expected["source_line"] - 1].startswith(label + "("),
                f"{label}: source definition has moved")
        if report_format == "cli":
            key = "[Checked admission inventory] "
            inventories = [
                json.loads(line[len(key):])
                for line in (stage / f"{name}.stderr").read_text().splitlines()
                if line.startswith(key)
            ]
            require(len(inventories) == 1, f"{label}: missing or repeated admission inventory")
            inventory = inventories[0]
        else:
            inventory = json.loads((stage / f"{name}.json").read_text())["checked_admission_inventory"]
        code = int((stage / f"{name}.exit").read_text())
        verify_refusal(inventory, code, expected, label)
        print(f"{label} verified at {expected['first_outstanding']['backedge']}")


def verify_negatives(pins, checkpoint):
    def rejects(label, match, run):
        try:
            run()
        except SystemExit as error:
            require(match in str(error), f"{label}: unexpected verification failure: {error}")
        else:
            raise SystemExit(f"{label}: verification accepted the altered record")
        print(f"Rejected {label}")

    rejects("wrong commit", "compiler commit",
            lambda: verify_identity("0" * 40, pins["compiler_tree"], pins))
    rejects("wrong tree", "compiler tree",
            lambda: verify_identity(pins["compiler_commit"], "0" * 40, pins))

    original = json.loads(gzip.decompress((RECEIPT / "level-12-report.json.gz").read_bytes()))
    original = original["checked_admission_inventory"]
    expected = checkpoint["level12"]
    verify_refusal(original, 1, expected, "baseline")
    wrong = copy.deepcopy(original)
    wrong["nested_byte_tables"]["first_outstanding"]["reason"] = "unrelated failure"
    rejects("wrong refusal with exit 1", "unexpected lowered edge",
            lambda: verify_refusal(wrong, 1, expected, "wrong refusal"))
    for label, reads in (("wrong attributed read", [436]), ("additional attributed read", [435, 436])):
        wrong = copy.deepcopy(original)
        row = next(row for row in wrong["nested_byte_tables"]["regions"] if row["iteration"] == 12)
        row["proof"]["downstream"]["consuming_read_sites"] = reads
        rejects(label, "attributed reads differ",
                lambda: verify_refusal(wrong, 1, expected, label))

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
    parser.add_argument("--frozen-inputs-only", action="store_true")
    parser.add_argument("--fresh", type=Path)
    parser.add_argument("--report-format", choices=("cli", "isolated"), default="cli")
    parser.add_argument("--negative-checks", action="store_true")
    args = parser.parse_args()
    pins = json.loads((RECEIPT / "pins.json").read_bytes())
    checkpoint = json.loads((ROOT / "checkpoint-refusals.json").read_bytes())
    for name, digest in checkpoint["witness"]["inputs_sha256"].items():
        require(sha(ROOT / "entry-composition" / name) == digest, f"witness digest differs for {name}")
    verify_receipt(args.receipt, pins)
    if args.checkout:
        verify_checkout(args.checkout, pins, checkpoint=not args.frozen_inputs_only)
    if args.assembled_level6:
        require(
            sha(args.assembled_level6) == pins["level6_assembled_source_sha256"],
            "assembled Level 6 source differs",
        )
    if args.fresh:
        require(not args.frozen_inputs_only, "Fresh checkpoint refusals require the pinned checkout")
        require(sha(args.fresh / "mechdeflate_level6.mec") == pins["level6_assembled_source_sha256"],
                "assembled Level 6 source differs")
        verify_fresh(args.fresh, checkpoint, args.checkout, args.report_format)
    if args.negative_checks:
        verify_negatives(pins, checkpoint)
    print("Candidate pins, checked refusals, exact sampler read and focused observations verified")


if __name__ == "__main__":
    main()
