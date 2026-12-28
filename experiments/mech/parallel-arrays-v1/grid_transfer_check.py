"""Replay one compact source on two compiler revisions and the M1 hybrid path."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from draft16_grids import COMPACT, compare, compile_grid, measure, nas_control
from draft16_report import validate
from draft16_suite import archive, check
from run import file_digest


def paired(workers, folder, prior):
    # NAS A and B have the same input bytes but different iteration counts.
    data = (folder / "rhs.bin").read_bytes()
    for case in prior["runs"][:2]:
        check(file_digest(folder / "rhs.bin"), case["input_sha256"], "grid")
        for order in (["checked", "current"], ["current", "checked"]):
            row = dict(dataset=case["dataset"], order=order, input_sha256=case["input_sha256"])
            for key in order:
                sample = measure(workers[key], case["n"], case["steps"], data, False)
                check(sample["result"], case["residual"].hex(), "paired FP64 result")
                row[key] = sample
            yield row


def qualify(mech, previous, nas, folder):
    prior = archive("apple-m1-full-draft16/multigrid")
    validate("multigrid", prior)
    check(subprocess.check_output(["git", "diff", "HEAD"], cwd=mech), b"", "Mech worktree")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=mech, text=True).strip()
    report = dict(mech_revision=revision, previous_revision=prior["mech_revision"], builds={})
    driver = mech / "target/release/examples/polybench_qualification"
    workers = {}
    for key in ("checked", "current", "hybrid"):
        root = folder / key
        build = compile_grid(mech, previous if key == "checked" else driver, root, key == "hybrid", COMPACT)
        meta = json.loads((root / "emit-compact.metadata.json").read_text())
        build["scans"] = dict(Counter(s["kind"] for s in meta.get("indexed_scans", [])))
        build["worker_sha256"] = file_digest(root / "worker")
        if key == "checked":
            check(build["object_sha256"], prior["runs"][0]["build"]["object_sha256"], "previous code")
        else:
            check(build["scans"], {"expand-positions": 2, "compress-positions": 2}, "transfer sites")
            filtered = any(g.get("compression_bound") is not None for g in build["grids"])
            check(filtered, key == "current", "filtered grid")
        report["builds"][key] = build
        workers[key] = root / "worker"
        print(key, build["object_sha256"], build["scans"], flush=True)
    report["runs"] = list(compare(workers))
    print("matched", len(report["runs"]), "cases", flush=True)
    report["nas"] = nas_control(workers, nas, folder)
    print("matched NAS A", flush=True)
    report["paired"] = list(paired(workers, folder, prior))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for opt in ("mech", "previous", "nas", "work"):
        parser.add_argument("--" + opt, required=True, type=lambda p: Path(p).resolve())
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    results = qualify(args.mech, args.previous, args.nas, args.work)
    (args.work / "grid-controls.json").write_text(json.dumps(results, indent=2, allow_nan=False)+"\n")
