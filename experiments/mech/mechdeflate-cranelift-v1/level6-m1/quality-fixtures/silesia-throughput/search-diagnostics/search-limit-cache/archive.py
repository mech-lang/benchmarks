"""Store the search-limit and vector refill comparisons and exact replay package."""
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
    cli.add_argument("--other-full", action="append", default=[])
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / "starting-qualification.json")
    previous = Path(prior["qualified_report"]).parent
    former_silesia = load(previous / "summary.json")["full"]["silesia"]["candidate"]
    retained_wins = set(former_silesia["wins_both_directions_and_size"])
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
        "rewrite-search-limits.py": stage / "rewrite-search-limits.py",
        "refill-vector.s": stage / "refill-vector.s",
        "refill-vector.bin": stage / "refill-vector.bin",
        "proof/advance-literal.py": root / "literal-admission/advance-literal.py",
        "proof/inspect-private-frame.py": root / "literal-admission/inspect-private-frame.py",
        "witness/witness-uniform-prefix.py": root / "search-exit-proof/witness-uniform-prefix.py",
        "witness/check-refill.py": root / "linear-history-refill/check-refill.py",
        "witness/check-fill.py": root / "guarded-history-fill/check-fill.py",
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
        focus = {"nci", "osdb", "reymont", "samba", "sao", "webster", "xml"}
        assert all(set(load(run / f"{d}.json")) == focus for d in ("forward", "reverse"))
        exact = tools["verify"](stage, mode, prior, lab)
        timings, seconds = tools["timings"](run, exact, mode, "parity", len(focus), 1)
        transform = load(handled)
        link = load(stage / mode / "native-rewrite-check.json")
        files[f"{mode}/transform.json"] = handled
        proof = transform["proof"]
        arguments = ["--scope", proof["scope"]]
        arguments += [flag for flag, enabled in (
            ("--sink-distance", "distance_spill" in proof),
            ("--reuse-length", "reconstructed_lengths" in proof),
            ("--split-selection", "split_selection" in proof),
            ("--head-rejection", "head_rejection" in proof),
            ("--fast-lazy-score", "fast_lazy_score" in proof),
        ) if enabled]
        has_vector = "vector_refill" in proof
        if has_vector:
            witness = load(stage / mode / "witness/result.json")
            assert witness["code"] == proof["vector_refill"]["sha256"] == digest(files["refill-vector.bin"])
            artifacts = {"refill_witness": witness}
        else:
            artifacts = {}
        pins["variants"][mode] = {
            "worker": digest(stage / mode / "worker"),
            "object": digest(stage / mode / "program.o"),
            "arguments": arguments, "vector_refill": has_vector,
        }
        assert pins["variants"][mode]["worker"] == link["worker"]
        assert link["updated_words"] == len(transform["word_changes"]) and link["unchanged_symbol_addresses"] == 899
        assert transform["refill_code"] == digest(refill / "region.bin")
        screens[mode] = {"seconds": seconds, "scores": score(timings, "candidate"), "link": link}
        data[mode] = {"stream_checks": exact, "screen": timings, **artifacts}
    assert screens
    pins["inputs"] = {name: digest(path) for name, path in files.items()}
    summary = {"previous_seconds": prior["candidate_seconds"], "target_seconds": prior["target_seconds"],
               "screens": screens, "pins": pins}
    comparisons = {}
    for mode in dict.fromkeys(([args.full] if args.full else []) + args.other_full):
        exact = data[mode]["stream_checks"]
        fixtures, ftimes = tools["timings"](stage / f"{mode}-full-fixtures", exact, mode, "incumbent", 81, 3)
        silesia, times = tools["timings"](stage / f"{mode}-full-silesia", exact, mode, "parity", 12, 1)
        scores = {actor: score(fixtures, actor) for actor in ("candidate", "incumbent")}
        comparisons[mode] = {
            "variant": mode, "silesia_seconds": times, "fixture_seconds": ftimes, "fixtures": scores,
            "silesia": {actor: score(silesia, actor) for actor in ("candidate", "parity")},
            "link_check": screens[mode]["link"], "transform": load(files[f"{mode}/transform.json"]),
        }
        comparisons[mode]["new_absolute_best"] = (
            times["pooled"]["candidate"] < prior["candidate_seconds"]
            and all(times[d]["candidate"] < times[d]["parity"] for d in ("forward", "reverse"))
            and len(scores["candidate"]["wins_both_directions_and_size"]) == 81
            and retained_wins
                <= set(comparisons[mode]["silesia"]["candidate"]["wins_both_directions_and_size"])
        )
        data[mode]["full"] = {"fixtures": fixtures, "silesia": silesia}
    if comparisons:
        summary["full_comparisons"] = comparisons
    if args.full:
        summary["full"] = comparisons[args.full]
        summary["new_absolute_best"] = summary["full"]["new_absolute_best"]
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
    print(report)


if __name__ == "__main__":
    main()
