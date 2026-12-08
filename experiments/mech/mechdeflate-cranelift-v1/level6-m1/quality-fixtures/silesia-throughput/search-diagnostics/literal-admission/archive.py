"""Store the paired literal-admission trials and exact replay package."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--full")
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / "starting-qualification.json")
    previous = Path(prior["qualified_report"]).parent
    report = previous.parent / stage.name
    report.mkdir(exist_ok=True)
    tools = run_path(str(root / "guarded-history-fill/archive.py"))
    score = run_path(str(lab / "quality-round/archive-huffman-and-probe-trials.py"))["strict_score"]
    parent = Path(prior["artifact"])
    native = Path(prior["parser_native"])
    refill = Path(prior["refill_native"])
    files = {
        "parent-summary.json": previous / "summary.json",
        "layout.json": root / "hot-output-appends/hot-coalesced-count-update/object-report.json",
        "original-parser/region.bin": native / "region.bin",
        "original-parser/region.relocs": native / "region.relocs",
        "original-parser/extension.bin": native / "extension.bin",
        "original-refill/region.bin": refill / "region.bin",
        "original-refill/region.relocs": refill / "region.relocs",
        "advance-literal.py": stage / "advance-literal.py",
        "check-linked-branches.py": stage / "check-linked-branches.py",
        "inspect-private-frame.py": stage / "inspect-private-frame.py",
        "replace-region.py": root / "parser-spill-attribution/replay/replace-region.py",
        "check-link.py": root / "guarded-history-fill/check-link.py",
        "check-anchor.py": root / "linear-history-refill/check-anchor.py",
        "check-shift-only.py": root / "short-numeric-phase/check-shift-only.py",
        "liveness.py": root / "search-exit-proof/combine-native-miss-checks.py",
    }
    pins = {"base": {"worker": digest(parent / "worker"), "object": digest(parent / "program.o")},
            "link_inputs": load(previous / "build-pins.json")["link_inputs"], "variants": {}}
    previous_replay = load(previous / "replay-hashes.json")
    assert all(previous_replay[key] == val for key, val in pins["base"].items())
    screens, data = {}, {}
    for handled in sorted(stage.glob("*-transform.json")):
        mode = handled.name.removesuffix("-transform.json")
        run = stage / f"{mode}-timing"
        if not (run / "reverse.json").is_file():
            continue
        focus = {"dickens", "nci", "reymont", "samba", "webster", "xml"}
        assert all(set(load(run / f"{d}.json")) == focus for d in ("forward", "reverse"))
        exact = tools["verify"](stage, mode, prior, lab)
        timings, seconds = tools["timings"](run, exact, mode, "parity", 6, 1)
        transform = load(handled)
        link = load(stage / mode / "native-rewrite-check.json")
        files[f"{mode}/transform.json"] = handled
        pins["variants"][mode] = {
            "worker": digest(stage / mode / "worker"),
            "object": digest(stage / mode / "program.o"),
            "gate": transform["gate"], "fold_scan": transform["fold_scan"],
        }
        assert pins["variants"][mode]["worker"] == link["worker"]
        assert link["updated_words"] == len(transform["word_changes"]) and link["unchanged_symbol_addresses"] == 899
        assert transform["refill_code"] == digest(refill / "region.bin")
        screens[mode] = {"seconds": seconds, "scores": score(timings, "candidate"), "link": link}
        data[mode] = {"stream_checks": exact, "screen": timings}
    assert screens
    pins["inputs"] = {name: digest(path) for name, path in files.items()}
    summary = {"previous_seconds": prior["candidate_seconds"], "target_seconds": prior["target_seconds"],
               "screens": screens, "pins": pins}
    if args.full:
        mode = args.full
        exact = data[mode]["stream_checks"]
        fixtures, ftimes = tools["timings"](stage / f"{mode}-full-fixtures", exact, mode, "incumbent", 81, 3)
        silesia, times = tools["timings"](stage / f"{mode}-full-silesia", exact, mode, "parity", 12, 1)
        scores = {actor: score(fixtures, actor) for actor in ("candidate", "incumbent")}
        summary["full"] = {
            "variant": mode, "silesia_seconds": times, "fixture_seconds": ftimes, "fixtures": scores,
            "silesia": {actor: score(silesia, actor) for actor in ("candidate", "parity")},
            "link_check": screens[mode]["link"], "transform": load(files[f"{mode}/transform.json"]),
        }
        summary["new_absolute_best"] = (
            times["pooled"]["candidate"] < prior["candidate_seconds"]
            and all(times[d]["candidate"] < times[d]["parity"] for d in ("forward", "reverse"))
            and len(scores["candidate"]["wins_both_directions_and_size"]) == 81
        )
        data["full"] = {"fixtures": fixtures, "silesia": silesia}
    write(report / "summary.json", summary)
    write(report / "build-pins.json", pins)
    with gzip.open(report / "observations.json.gz", "wt", compresslevel=1) as stream:
        json.dump(data, stream)
    with tarfile.open(report / "native-inputs.tar.gz", "w:gz", compresslevel=1) as bundle:
        bundle.add(report / "build-pins.json", "build-pins.json")
        for name, path in files.items():
            bundle.add(path.resolve(), name)
    for name in ("archive.py", "replay.py", "qualify.sh", "link-and-screen.sh", "verify.py", "starting-qualification.json"):
        copyfile(stage / name, report / name)
    profile = root / "tally-thread-profile"
    with tarfile.open(report / "profile-inputs.tar.gz", "w:gz", compresslevel=1) as bundle:
        for name in ("samples", "sample.py", "build-profile-host.py", "map-profile.py", "thread-sampler.c.txt",
                     "profile-partial.json", "build-pins.json", "starting-qualification.json"):
            bundle.add(profile / name, name)
    print(report)


if __name__ == "__main__":
    main()
