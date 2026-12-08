"""Archive the complete M1 history refill comparisons and proof inputs."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile


RECIPES = {
    "packed-64": (64, "ordered"),
    "packed-32": (32, "ordered"),
    "packed-32-early": (32, "early"),
    "packed-32-forwarded": (32, "forwarded"),
}


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--full", choices=RECIPES, default="packed-32")
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    starting = load(stage / "starting-qualification.json")
    previous = Path(starting["qualified_report"]).parent
    report = previous.parent / stage.name
    report.mkdir(exist_ok=True)
    tools = run_path(str(root / "guarded-history-fill/archive.py"))
    score = run_path(str(lab / "quality-round/archive-huffman-and-probe-trials.py"))["strict_score"]
    parent = Path(starting["artifact"])
    kernels = root / "linear-history-refill"
    source = kernels / "walking-helper-native"
    files = {
        "layout.json": root / "hot-output-appends/hot-coalesced-count-update/object-report.json",
        "original-kernel/region.bin": source / "region.bin",
        "original-kernel/region.relocs": source / "region.relocs",
        "pack-refill-gaps.py": stage / "pack-refill-gaps.py",
        "check-kernel-only.py": root / "refill-kernel-registers/check-kernel-only.py",
        "replace-region.py": root / "parser-spill-attribution/replay/replace-region.py",
        "check-anchor.py": kernels / "check-anchor.py",
        "check-link.py": root / "guarded-history-fill/check-link.py",
        "refill-witness.py": kernels / "check-refill.py",
        "refill-model.py": root / "guarded-history-fill/check-fill.py",
        "boundary-witness.py": root / "search-exit-proof/witness-uniform-prefix.py",
        "refill-admission.py": root / "guarded-history-fill/fuse-fill.py",
    }
    base = {key: digest(parent / name) for key, name in (("object", "program.o"), ("worker", "worker"))}
    old_pins = load(previous / "replay-hashes.json")
    assert all(old_pins[key] == value for key, value in base.items())
    pins = {"base": base, "link_inputs": load(previous / "build-pins.json")["link_inputs"], "variants": {}}
    observations, screens = {}, {}
    focus = {"dickens", "nci", "reymont", "samba", "webster", "xml"}
    for name, (width, schedule) in RECIPES.items():
        run = stage / f"{name}-timing"
        if not all((run / f"{d}.json").is_file() and set(load(run / f"{d}.json")) == focus
                   for d in ("forward", "reverse")):
            continue
        path = stage / name
        witness = load(path / "witness/result.json")
        proof = load(path / "kernel-check.json")
        files[f"{name}/transform.json"] = stage / f"{name}-transform.json"
        assert witness["code"] == proof["kernel_sha256"] == load(files[f"{name}/transform.json"])["candidate_kernel"]
        assert proof["symbol_count"] == 899
        assert witness["long_fills"] == {"cases": 40, "positions": 524336}
        assert witness["mixed_and_boundary_runs"] == {"cases": 26, "positions": 3900}
        exact = tools["verify"](stage, name, starting, lab)
        timing, seconds = tools["timings"](run, exact, name, "parity", 6, 1)
        pins["variants"][name] = {
            "object": digest(path / "program.o"), "worker": digest(path / "worker"),
            "width": width, "schedule": schedule,
        }
        observations[name] = {"stream_checks": exact, "screen": timing}
        screens[name] = {"seconds": seconds, "candidate": score(timing, "candidate"),
                         "link": proof, "witness": witness}

    qualifications = {}
    for mode in observations:
        fixtures_path = stage / f"{mode}-full-fixtures"
        silesia_path = stage / f"{mode}-full-silesia"
        if not all((folder / f"{d}.json").is_file() and len(load(folder / f"{d}.json")) == size
                   for folder, size in ((fixtures_path, 81), (silesia_path, 12))
                   for d in ("forward", "reverse")):
            continue
        exact = observations[mode]["stream_checks"]
        fixtures, fixture_times = tools["timings"](fixtures_path, exact, mode, "incumbent", 81, 3)
        silesia, times = tools["timings"](silesia_path, exact, mode, "parity", 12, 1)
        fixture_scores = {r: score(fixtures, r) for r in ("candidate", "incumbent")}
        silesia_scores = {r: score(silesia, r) for r in ("candidate", "parity")}
        improves = (
            times["pooled"]["candidate"] < starting["candidate_seconds"]
            and all(times[d]["candidate"] < times[d]["parity"] for d in ("forward", "reverse"))
            and len(fixture_scores["candidate"]["wins_both_directions_and_size"]) == 81
        )
        qualifications[mode] = {
            "variant": mode, "fixture_seconds": fixture_times, "silesia_seconds": times,
            "fixtures": fixture_scores, "silesia": silesia_scores, "link_check": screens[mode]["link"],
            "transform": load(files[f"{mode}/transform.json"]), "new_absolute_best": improves,
        }
        observations[mode]["full"] = {"fixtures": fixtures, "silesia": silesia}
    selected = qualifications[args.full]
    observations["full"] = observations[args.full]["full"]
    pins["inputs"] = {name: digest(path) for name, path in files.items()}
    save(report / "build-pins.json", pins)
    save(report / "summary.json", {
        "previous_seconds": starting["candidate_seconds"], "target_seconds": starting["target_seconds"],
        "screens": screens, "pins": pins, "new_absolute_best": selected["new_absolute_best"],
        "full": selected, "full_trials": qualifications,
    })
    with tarfile.open(report / "native-inputs.tar.gz", "w:gz", compresslevel=1) as bundle:
        bundle.add(report / "build-pins.json", "build-pins.json")
        for name, path in files.items():
            bundle.add(path, name)
    with gzip.open(report / "observations.json.gz", "wt", compresslevel=1) as stream:
        json.dump(observations, stream)
    for name in ("replay.py", "archive.py", "verify.py", "link-and-screen.sh", "qualify.sh", "starting-qualification.json"):
        copyfile(stage / name, report / name)
    print(report)


if __name__ == "__main__":
    main()
