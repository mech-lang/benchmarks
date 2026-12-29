"""Compare compact grid sources on two compiler revisions and the M1 hybrid path."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from draft16_grids import COMPACT, compare, compile_grid, measure, nas_control
from draft16_report import TYPED_GRID, record_control, validate
from draft16_suite import archive, check
from grid_transfer_report import TYPED_ARCHIVES
from run import file_digest


def paired(workers, folder, prior):
    # NAS A and B have the same input bytes but different iteration counts.
    data = (folder / "rhs.bin").read_bytes()
    for case in prior["runs"][:2]:
        check(file_digest(folder / "rhs.bin"), case["input_sha256"], "grid")
        keys = [key for key in workers if key != "hybrid"]
        for order in (keys, keys[::-1]):
            row = dict(dataset=case["dataset"], order=order, input_sha256=case["input_sha256"])
            for key in order:
                sample = measure(workers[key], case["n"], case["steps"], data, False)
                check(sample["result"], case["residual"].hex(), "paired FP64 result")
                row[key] = sample
            yield row


def qualify(mech, previous, nas, folder, *, typed=False, same_source=False, previous_archive=None):
    if previous_archive is not None and (not same_source or previous_archive not in TYPED_ARCHIVES):
        raise ValueError("choose a typed archive with --same-source")
    if same_source:
        typed = True
        previous_archive = previous_archive or TYPED_ARCHIVES[0]
        prior = archive(f"{previous_archive}/multigrid")
    else:
        prior = archive("apple-m1-grid-transfers/multigrid" if typed else "apple-m1-full-draft16/multigrid")
    validate("multigrid", prior, typed=same_source)
    check(subprocess.check_output(["git", "diff", "HEAD"], cwd=mech), b"", "Mech worktree")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=mech, text=True).strip()
    report = dict(mech_revision=revision, previous_revision=prior["mech_revision"], builds={})
    driver = mech / "target/release/examples/polybench_qualification"
    workers = {}
    # Run the preceding source on both compilers to separate the compiler
    # improvement from the effect of moving the pointwise consumer.
    variants = ("checked", "current", "hybrid")
    if same_source:
        report["same_source"] = True
        report["previous_archive"] = previous_archive
    elif typed:
        variants = ("checked", "unchanged", "record", "current", "hybrid")
    for key in variants:
        root = folder / key
        source = COMPACT.with_name(TYPED_GRID) if same_source or (typed and key in ("current", "hybrid")) else COMPACT
        if key == "checked" and same_source:
            # An exact copy of the archived worker can be run directly.
            # Otherwise compile from source with the previous driver below.
            earlier = archive(f"{previous_archive}/grid-controls")["builds"]["current"]
            if file_digest(previous) == earlier["worker_sha256"]:
                check(file_digest(source), earlier["source_sha256"], "previous source")
                check(earlier["object_sha256"], prior["runs"][0]["build"]["object_sha256"], "previous code")
                report["previous_worker_reused"] = True
                report["builds"][key] = earlier
                workers[key] = previous
                continue
        if key == "record":
            source = folder / "record-control.mec"
            source.write_bytes(record_control())
        build = compile_grid(mech, previous if key == "checked" else driver, root, key == "hybrid", source)
        meta = json.loads((root / "emit-compact.metadata.json").read_text())
        build["scans"] = dict(Counter(s["kind"] for s in meta.get("indexed_scans", [])))
        build["expansions"] = [s for s in meta.get("indexed_scans", []) if s["kind"] == "expanded-grid"]
        build["worker_sha256"] = file_digest(root / "worker")
        if key == "checked":
            check(build["object_sha256"], prior["runs"][0]["build"]["object_sha256"], "previous code")
        else:
            expected = {"expand-positions": 2, "compress-positions": 2}
            if key != "hybrid" and typed:
                expected["expanded-grid"] = 2
            check(build["scans"], expected, "transfer sites")
            filtered = any(g.get("compression_bound") is not None for g in build["grids"])
            check(filtered, key != "hybrid", "filtered grid")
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--same-source", action="store_true", help="hold the structural record source fixed on both compilers")
    mode.add_argument("--typed", action="store_true", help="compare the named coefficient record and previous source")
    parser.add_argument("--previous-archive", choices=TYPED_ARCHIVES,
                        help="select the timed compiler revision to compare with --same-source")
    for opt in ("mech", "previous", "nas", "work"):
        parser.add_argument("--" + opt, required=True, type=lambda p: Path(p).resolve())
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    results = qualify(args.mech, args.previous, args.nas, args.work, typed=args.typed,
                      same_source=args.same_source, previous_archive=args.previous_archive)
    (args.work / "grid-controls.json").write_text(json.dumps(results, indent=2, allow_nan=False)+"\n")
