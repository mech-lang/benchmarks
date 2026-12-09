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


def cli_inventory(stderr):
    prefix = "[Checked admission inventory] "
    reports = [json.loads(line[len(prefix):]) for line in stderr.splitlines() if line.startswith(prefix)]
    require(len(reports) == 1, "missing or repeated CLI admission inventory")
    return reports[0]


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
            inventory = cli_inventory((stage / f"{name}.stderr").read_text())
        else:
            inventory = json.loads((stage / f"{name}.json").read_text())["checked_admission_inventory"]
        code = int((stage / f"{name}.exit").read_text())
        verify_refusal(inventory, code, expected, label)
        print(f"{label} verified at {expected['first_outstanding']['backedge']}")



def successor_inventory(name):
    path = ROOT / "two-level-library" / f"{name}-report.json.gz"
    return json.loads(gzip.decompress(path.read_bytes()))["checked_admission_inventory"]


def verify_successor_observation(name, actual, status):
    expected = successor_inventory("level12" if name == "combined" else name)
    actual_tables = actual["nested_byte_tables"]
    expected_tables = expected["nested_byte_tables"]
    if name == "witness":
        require(status == 0 and actual_tables["first_outstanding"] is None,
                "successor witness: expected successful checked emission")
    else:
        require(status == 1, f"successor {name}: expected checked refusal with exit 1")
        first = expected_tables["first_outstanding"]
        require(actual_tables["first_outstanding"] == first,
                f"successor {name}: unexpected lowered edge, origin or outstanding obligation")
        expected_tail, = (loop for loop in expected["loops"] if loop["header"] == first["site"])
        actual_tails = [loop for loop in actual["loops"] if loop["header"] == first["site"]]
        require(len(actual_tails) == 1
                and actual_tails[0]["canonical_values"] == expected_tail["canonical_values"]
                and actual_tails[0]["backedges"] == expected_tail["backedges"],
                f"successor {name}: lowered Tail differs from the pinned source function")
    for key in ("regions", "reductions", "repeat_scans", "tallies"):
        consumed = lambda tables: [entry for entry in tables[key] if entry.get("consumed")]
        require(consumed(actual_tables) == consumed(expected_tables),
                f"successor {name}: consumed {key} differ")
    for key in ("scanned_cursors", "whole_entry"):
        require(actual_tables[key] == expected_tables[key], f"successor {name}: {key} differ")


def verify_successor(stage, checkout, successor):
    stage_identity = (stage / "compiler.inputs").read_text().splitlines()[:2]
    require(len(stage_identity) == 2, "successor: missing CLI build identity")
    verify_identity(*stage_identity, successor)
    source = checkout / "libraries" / "mechdeflate" / "mechdeflate.mec"
    for name, function, line in (
        ("level6", "optimal-build-parse-alphabet", 2472),
        ("level12", "optimal-block-loop", 609),
    ):
        require(source.read_text().splitlines()[line - 1].startswith(function + "("),
                f"{function}: source definition has moved")
        if name == "level6":
            assembled = (stage / "mechdeflate_level6.mec").read_text()
            require(any(row.startswith(function + "(") for row in assembled.splitlines()),
                    f"{function}: absent from frozen Level 6")
    for name in ("witness", "level6", "level12", "combined"):
        status = int((stage / f"{name}.exit").read_text())
        if name == "witness":
            report = json.loads((stage / name / "checked-compiler-report.json").read_bytes())
            inventory = report["checked_admission_inventory"]
        else:
            stderr = (stage / f"{name}.stderr").read_text()
            inventory = cli_inventory(stderr)
            require(not (stage / name).exists(), f"successor {name}: refusal emitted a package")
        verify_successor_observation(name, inventory, status)
        if name != "witness":
            error = [line for line in stderr.splitlines() if line.startswith("Error: ")]
            reason = inventory["nested_byte_tables"]["first_outstanding"]["reason"]
            module = "mechdeflate_level6" if name == "level6" else "mechdeflate"
            require(len(error) == 1 and "InvalidPlan" in error[0] and reason in error[0]
                    and f"compiling checked compact library module {module}:" in error[0],
                    f"successor {name}: terminal CLI diagnostic differs from the refusal")
        if name == "witness":
            print("Successor witness emitted through selected code")
        else:
            first = inventory["nested_byte_tables"]["first_outstanding"]
            print(f"Successor {name} verified at {first['backedge']}: {first['reason']}")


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
    successor = successor_inventory("level12")
    verify_successor_observation("combined", successor, 1)
    wrong = copy.deepcopy(successor)
    wrong["nested_byte_tables"]["first_outstanding"]["reason"] = "unrelated failure"
    rejects("successor wrong refusal with exit 1", "unexpected lowered edge",
            lambda: verify_successor_observation("combined", wrong, 1))
    wrong = copy.deepcopy(successor)
    wrong["nested_byte_tables"]["scanned_cursors"]["14"]["nonzero_continuation"] = [2158, 2482]
    rejects("successor wrong continuation", "scanned_cursors differ",
            lambda: verify_successor_observation("level12", wrong, 1))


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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--frozen-inputs-only", action="store_true")
    mode.add_argument("--successor", action="store_true")
    parser.add_argument("--fresh", type=Path)
    parser.add_argument("--report-format", choices=("cli", "isolated"), default="cli")
    parser.add_argument("--negative-checks", action="store_true")
    args = parser.parse_args()
    pins = json.loads((RECEIPT / "pins.json").read_bytes())
    checkpoint = json.loads((ROOT / "checkpoint-refusals.json").read_bytes())
    for name, digest in checkpoint["witness"]["inputs_sha256"].items():
        require(sha(ROOT / "entry-composition" / name) == digest, f"witness digest differs for {name}")
    verify_receipt(args.receipt, pins)
    successor = None
    if args.successor:
        commit, tree = (ROOT / "two-level-library" / "compiler-revision.txt").read_text().split()
        successor = dict(pins, compiler_commit=commit, compiler_tree=tree)
    if args.checkout:
        verify_checkout(args.checkout, successor or pins, checkpoint=not args.frozen_inputs_only)
    if args.assembled_level6:
        require(
            sha(args.assembled_level6) == pins["level6_assembled_source_sha256"],
            "assembled Level 6 source differs",
        )
    if args.fresh:
        require(not args.frozen_inputs_only, "Fresh checkpoint refusals require the pinned checkout")
        require(sha(args.fresh / "mechdeflate_level6.mec") == pins["level6_assembled_source_sha256"],
                "assembled Level 6 source differs")
        if successor:
            require(args.checkout is not None and args.report_format == "cli",
                    "The successor checkpoint requires a checkout and standard CLI reports")
            verify_successor(args.fresh, args.checkout, successor)
        else:
            verify_fresh(args.fresh, checkpoint, args.checkout, args.report_format)
    if args.negative_checks:
        verify_negatives(pins, checkpoint)
        if successor:
            for field, actual in (
                ("commit", (pins["compiler_commit"], successor["compiler_tree"])),
                ("tree", (successor["compiler_commit"], pins["compiler_tree"])),
            ):
                try:
                    verify_identity(*actual, successor)
                except SystemExit as error:
                    require(f"compiler {field}" in str(error), str(error))
                else:
                    raise SystemExit(f"accepted wrong successor compiler {field}")
                print(f"Rejected wrong successor compiler {field}")
    print("Candidate pins, checked refusals, exact sampler read and focused observations verified")


if __name__ == "__main__":
    main()
