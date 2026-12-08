"""Preserve every stream check and timing block with a byte-exact replay."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile


RECIPES = {
    "paired-return-copies": "pair-return-copies.py",
    "coalesced-return-slots": "coalesce-return-slots.py",
    "compact-selection-gates": "compact-selection-gates.py",
    "compact-count-update": "compact-count-update.py",
}


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--full", choices=(*RECIPES, "coalesced-count-update"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    hot = root / "hot-output-appends"
    prior = read(stage / "starting-qualification.json")
    previous = Path(prior["qualified_report"]).parent
    report = previous.parent / stage.name
    report.mkdir(exist_ok=True)
    tools = run_path(str(root / "guarded-history-fill/archive.py"))
    score = run_path(str(lab / "quality-round/archive-huffman-and-probe-trials.py"))["strict_score"]
    full_mode = args.full
    prior_link = read(previous / "build-pins.json")
    prior_native = hot / "hot-short-fixed-mask-native"
    first_rewrite = hot / "hot-paired-return-copies"
    parent = Path(prior["artifact"])
    files = {
        "layout.json": first_rewrite / "object-report.json",
        "parent-summary.json": previous / "summary.json",
        "original-parser/region.bin": prior_native / "region.bin",
        "original-parser/region.relocs": prior_native / "region.relocs",
        "replace-region.py": root / "parser-spill-attribution/replay/replace-region.py",
        "check-link.py": root / "guarded-history-fill/check-link.py",
        "check-anchor.py": root / "linear-history-refill/check-anchor.py",
        "check-shift-only.py": root / "short-numeric-phase/check-shift-only.py",
        "liveness.py": root / "search-exit-proof/combine-native-miss-checks.py",
    }
    pins = {
        "base": {"worker": digest(parent / "worker"), "object": digest(parent / "program.o")},
        "link_inputs": prior_link["link_inputs"],
        "variants": {},
    }
    assert pins["base"]["worker"] == digest(Path(prior["worker"]))
    assert read(previous / "replay-hashes.json")["object"] == pins["base"]["object"]

    recipes = RECIPES.copy()
    combined = "coalesced-count-update"
    if (stage / f"{combined}-timing/verified.json").is_file():
        recipes[combined] = "combine-proved-words.py"
    screens, observations = {}, {}
    for mode, recipe in recipes.items():
        run = stage / f"{mode}-timing"
        if not (run / "reverse.json").is_file():
            continue
        files[recipe] = stage / recipe
        files[f"{mode}/transform.json"] = hot / f"hot-{mode}-transform.json"
        transform = read(files[f"{mode}/transform.json"])
        link = read(stage / mode / "native-rewrite-check.json")
        exact = tools["verify"](stage, mode, prior, lab)
        timings, seconds = tools["timings"](run, exact, mode, "parity", 6, 1)
        pins["variants"][mode] = {
            "worker": digest(stage / mode / "worker"),
            "object": digest(stage / mode / "program.o"),
            "recipe": recipe,
        }
        if mode == combined:
            pins["variants"][mode]["components"] = [
                "coalesced-return-slots/transform.json", "compact-count-update/transform.json",
            ]
        assert link["worker"] == pins["variants"][mode]["worker"]
        assert link["updated_words"] == len(transform["word_changes"])
        assert link["unchanged_symbol_addresses"] == 899
        assert set(timings["verified"]) == {"dickens", "nci", "reymont", "samba", "webster", "xml"}
        screens[mode] = {"seconds": seconds, "scores": score(timings, "candidate"), "link_check": link}
        observations[mode] = {"stream_checks": exact, "screen": timings}

    assert screens
    pins["inputs"] = {name: digest(path) for name, path in files.items()}
    summary = {"previous_seconds": prior["candidate_seconds"], "target_seconds": prior["target_seconds"],
               "screens": screens, "pins": pins}
    if full_mode:
        mode = full_mode
        exact = observations[mode]["stream_checks"]
        fixtures, ftimes = tools["timings"](stage / f"{mode}-full-fixtures", exact, mode, "incumbent", 81, 3)
        silesia, times = tools["timings"](stage / f"{mode}-full-silesia", exact, mode, "parity", 12, 1)
        scores = {role: score(fixtures, role) for role in ("candidate", "incumbent")}
        summary["full"] = {
            "variant": mode, "fixture_seconds": ftimes, "silesia_seconds": times, "fixtures": scores,
            "silesia": {role: score(silesia, role) for role in ("candidate", "parity")},
            "link_check": screens[mode]["link_check"], "transform": read(files[f"{mode}/transform.json"]),
        }
        summary["new_absolute_best"] = (
            times["pooled"]["candidate"] < prior["candidate_seconds"]
            and all(times[direction]["candidate"] < times[direction]["parity"] for direction in ("forward", "reverse"))
            and len(scores["candidate"]["wins_both_directions_and_size"]) == 81
        )
        observations["full"] = {"fixtures": fixtures, "silesia": silesia}
        print(summary["full"]["silesia_seconds"])
    write(report / "build-pins.json", pins)
    write(report / "summary.json", summary)
    with tarfile.open(report / "native-inputs.tar.gz", "w:gz", compresslevel=1) as bundle:
        bundle.add(report / "build-pins.json", "build-pins.json")
        for item, source in files.items():
            bundle.add(source, item)
    with gzip.open(report / "observations.json.gz", "wt", compresslevel=1) as stream:
        json.dump(observations, stream)
    for name in ("replay.py", "archive.py", "qualify.sh", "link-and-screen.sh", "verify.py", "starting-qualification.json"):
        copyfile(stage / name, report / name)
    print(report)


if __name__ == "__main__":
    main()
