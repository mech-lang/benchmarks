"""Store match-link and return timings and the exact replay package."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from statistics import geometric_mean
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
        "rewrite-next-link.py": stage / "rewrite-next-link.py",
        "proof/advance-literal.py": root / "literal-admission/advance-literal.py",
        "proof/inspect-private-frame.py": root / "literal-admission/inspect-private-frame.py",
        "replace-region.py": root / "parser-spill-attribution/replay/replace-region.py",
        "check-link.py": root / "guarded-history-fill/check-link.py",
        "check-anchor.py": root / "linear-history-refill/check-anchor.py",
        "check-shift-only.py": root / "short-numeric-phase/check-shift-only.py",
        "liveness.py": root / "skip-match-work/liveness.py",
        "scan-input-backing/rewrite-scan-backing.py": root / "scan-input-backing/rewrite-scan-backing.py",
    }
    pins = {"base": {"worker": digest(parent / "worker"), "object": digest(parent / "program.o")},
            "link_inputs": load(previous / "build-pins.json")["link_inputs"], "variants": {}}
    previous_replay = load(previous / "replay-hashes.json")
    assert all(previous_replay[key] == val for key, val in pins["base"].items())
    screens, data, link_checks = {}, {}, {}
    for handled in sorted(stage.glob("*-transform.json")):
        mode = handled.name.removesuffix("-transform.json")
        run = stage / f"{mode}-timing"
        screened = (run / "reverse.json").is_file()
        full_measured = (stage / f"{mode}-full-silesia/reverse.json").is_file()
        if not screened and not full_measured:
            continue
        focus = {"mozilla", "ooffice", "mr", "x-ray", "osdb", "sao", "webster"}
        exact = tools["verify"](stage, mode, prior, lab)
        transform = load(handled)
        link = load(stage / mode / "native-rewrite-check.json")
        files[f"{mode}/transform.json"] = handled
        proof = transform["proof"]
        arguments = [f"--{key}" for key in ("initial", "lazy", "short-return", "known-result",
                                          "direct-score", "fixed-prefix", "suffix-order", "short-bound") if key in proof]
        pins["variants"][mode] = {
            "worker": digest(stage / mode / "worker"),
            "object": digest(stage / mode / "program.o"),
            "arguments": arguments,
        }
        assert pins["variants"][mode]["worker"] == link["worker"]
        assert link["updated_words"] == len(transform["word_changes"]) and link["unchanged_symbol_addresses"] == 899
        assert transform["refill_code"] == digest(refill / "region.bin")
        data[mode] = {"stream_checks": exact}
        link_checks[mode] = link
        if screened:
            assert all(set(load(run / f"{d}.json")) == focus for d in ("forward", "reverse"))
            timings, seconds = tools["timings"](run, exact, mode, "parity", len(focus), 1)
            screens[mode] = {"seconds": seconds, "scores": score(timings, "candidate"), "link": link}
            data[mode]["screen"] = timings
    assert data
    pins["inputs"] = {name: digest(path) for name, path in files.items()}
    summary = {"previous_seconds": prior["candidate_seconds"], "target_seconds": prior["target_seconds"],
               "screens": screens, "pins": pins}
    isolated = stage / "short-bound-only-link-check.json"
    if "short-bound" in pins["variants"] and isolated.is_file():
        check = load(isolated)
        assert check["updated_words"] == 5 and check["unchanged_symbol_addresses"] == 899
        assert check["worker"] == pins["variants"]["short-bound"]["worker"]
        summary["short_bound_text_delta"] = check
        copyfile(isolated, report / isolated.name)
    short = stage / "short-bound-focused"
    if (short / "reverse.json").is_file():
        mode = "short-bound-and-suffix"
        identity = load(short / "pins.json")
        assert identity["cycles"] == 3
        assert identity["actor_sha256"] == {
            "candidate": pins["variants"][mode]["worker"],
            "incumbent": pins["variants"]["fixed-prefix"]["worker"],
            "libdeflate": digest(lab / "libdeflate"),
        }
        checked = load(short / "verified.json")
        raw_short = {d: load(short / f"{d}.json") for d in ("forward", "reverse")}
        assert all(set(rows) == set(checked) for rows in raw_short.values())
        assert all(row["candidate"] == row["incumbent"] == row["libdeflate"] for row in checked.values())
        summary["focused_short"] = {
            name: {d: {
                "mech_before_ns": raw_short[d][name]["median_ns_per_call"]["incumbent"],
                "mech_after_ns": raw_short[d][name]["median_ns_per_call"]["candidate"],
                "time_over_paired_mech": geometric_mean(
                    b["ns"]["candidate"] / b["ns"]["incumbent"] for b in raw_short[d][name]["blocks"]
                ),
            } for d in raw_short} for name in checked
        }
        data[mode]["focused_short"] = {"pins": identity, "streams": checked, **raw_short}
    comparisons = {}
    for mode in dict.fromkeys(([args.full] if args.full else []) + args.other_full):
        exact = data[mode]["stream_checks"]
        fixtures, ftimes = tools["timings"](stage / f"{mode}-full-fixtures", exact, mode, "incumbent", 81, 3)
        silesia, times = tools["timings"](stage / f"{mode}-full-silesia", exact, mode, "parity", 12, 1)
        scores = {actor: score(fixtures, actor) for actor in ("candidate", "incumbent")}
        comparisons[mode] = {
            "variant": mode, "silesia_seconds": times, "fixture_seconds": ftimes, "fixtures": scores,
            "silesia": {actor: score(silesia, actor) for actor in ("candidate", "parity")},
            "link_check": link_checks[mode], "transform": load(files[f"{mode}/transform.json"]),
        }
        comparisons[mode]["faster_than_paired_mech"] = {
            d: times[d]["candidate"] < times[d]["parity"] for d in ("forward", "reverse", "pooled")
        }
        comparisons[mode]["eligible"] = (
            times["pooled"]["candidate"] < min(prior["candidate_seconds"], times["pooled"]["parity"])
            and len(scores["candidate"]["wins_both_directions_and_size"]) == 81
            and retained_wins
                <= set(comparisons[mode]["silesia"]["candidate"]["wins_both_directions_and_size"])
        )
        data[mode]["full"] = {"fixtures": fixtures, "silesia": silesia}
    if comparisons:
        summary["full_comparisons"] = comparisons
    if args.full:
        eligible = {mode: run for mode, run in comparisons.items() if run["eligible"]}
        def pooled_seconds(mode):
            return eligible[mode]["silesia_seconds"]["pooled"]["candidate"]

        def win_count(mode):
            return len(eligible[mode]["silesia"]["candidate"]["wins_both_directions_and_size"])

        fastest = min(eligible, key=pooled_seconds)
        best = min(eligible, key=lambda mode: (-win_count(mode), pooled_seconds(mode)))
        assert args.full == best
        summary["full"] = eligible[args.full]
        summary["fastest_full_variant"] = fastest
        summary["new_absolute_best"] = args.full == fastest
        summary["selection_basis"] = "Most Silesia wins in both traversals, then lowest pooled Silesia time"
    write(report / "summary.json", summary)
    write(report / "build-pins.json", pins)
    with gzip.open(report / "observations.json.gz", "wt", compresslevel=1) as stream:
        json.dump(data, stream)
    with tarfile.open(report / "native-inputs.tar.gz", "w:gz", compresslevel=1) as bundle:
        bundle.add(report / "build-pins.json", "build-pins.json")
        for name, path in files.items():
            bundle.add(path.resolve(), name)
    profile = root / "post-retry-profile"
    snapshot = load(profile / "starting-qualification.json")
    assert snapshot == prior and load(profile / "build-pins.json")["qualified_worker"] == pins["base"]["worker"]
    profiles = {"mech": load(profile / "profile-partial.json"),
                "libdeflate": load(root / "post-word-profile/reference-profile.json"),
                "mech_build_pins": load(profile / "build-pins.json")}
    if (stage / "short-profile.json").is_file():
        profiles["short_fixture"] = load(stage / "short-profile.json")
        profiles["short_fixture_samples"] = (stage / "short-sample.pcs").read_text()
    assert profiles["libdeflate"]["matched_debug_text"]
    with gzip.open(report / "profiles.json.gz", "wt", compresslevel=1) as stream:
        json.dump(profiles, stream)
    for name in ("archive.py", "replay.py", "qualify.sh", "link-and-screen.sh", "verify.py", "write-report.py", "source-build.json", "starting-qualification.json"):
        copyfile(stage / name, report / name)
    if "short_fixture" in profiles:
        copyfile(stage / "profile-short.py", report / "profile-short.py")
    print(report)


if __name__ == "__main__":
    main()
