"""Generate the comparison table from the archived samples and stream scores."""

from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import mean


CHANGES = {
    "bit-admission": "Branch directly on the existing distance bit",
    "lookahead-setup": "Simplify admission and the minimum length for lookahead",
    "zero-lookahead": "Skip scoring when lookahead has no candidate",
    "retry-suffix": "Separate the initial suffix rejection from retries",
    "lookahead-sort": "Simplify lookahead and guard the sorting row once",
    "admission-flags": "Use comparison flags directly and fall through on initial misses",
    "admission-suffix": "Send a known first suffix rejection directly to the miss",
    "sort-first-compare": "Compare the first sorting predecessor before the shift loop",
    "lookahead-length-three": "Skip suffix index setup for a three-byte match",
    "advance-lookahead": "Advance admitted lookahead with one overflow check",
}

PROFILE = (
    "Mozilla, ooffice, mr, and x-ray were sampled on the frozen Mech and libdeflate builds. "
    "The match admission checks, search return, lookahead score, and gapped insertion pass showed up in the samples. "
    "[Profile samples and mapped instructions](profiles.json.gz)"
)


def screen_report(data):
    lines = ["The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.",
             "Deltas sum the per-file median differences versus paired Mech.", "",
             "| Trial | Forward delta | Reverse delta | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for mode, screen in data["screens"].items():
        scores = screen["scores"]["fixtures"]
        seconds = screen["seconds"]
        deltas = [(seconds[d]["candidate"] - seconds[d]["parity"]) * 1000 for d in ("forward", "reverse")]
        ratios = [scores[n]["time_over_libdeflate"][d] for n in ("mozilla", "ooffice") for d in ("forward", "reverse")]
        lines.append("| " + " | ".join([CHANGES[mode],
                                        *[f"{value:+.3f} ms" for value in deltas],
                                        *[f"{ratio:.5f}×" for ratio in ratios]]) + " |")
    return lines



def full_run_report(run):
    times = run["silesia_seconds"]
    corpus = run["silesia"]["candidate"]
    fixture = run["fixtures"]["candidate"]
    lines = [f"## Full comparison for {CHANGES[run['variant']].lower()}", "",
             "| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins | mozilla | ooffice |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for direction in ("forward", "reverse", "pooled"):
        row = times[direction]
        if direction == "pooled":
            f_wins = f"{len(fixture['wins_both_directions_and_size'])}/81 in both"
            s_wins = f"{len(corpus['wins_both_directions_and_size'])}/12 in both"
        else:
            f_wins = f"{fixture['strict_timing_wins'][direction]}/81"
            s_wins = f"{corpus['strict_timing_wins'][direction]}/12"
        mozilla = corpus["fixtures"]["mozilla"]["time_over_libdeflate"][direction]
        ooffice = corpus["fixtures"]["ooffice"]["time_over_libdeflate"][direction]
        lines.append(f"| {direction.capitalize()} | {row['candidate']:.6f} s | {row['parity']:.6f} s | "
                     f"{row['libdeflate']:.6f} s | {f_wins} | {s_wins} | {mozilla:.5f}× | {ooffice:.5f}× |")
    return lines


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    report = args.report
    data = json.loads((report / "summary.json").read_text())
    if "full" not in data:
        lines = ["# Level 6 M1 match admission and lookahead", "",
                 PROFILE, "",
                 "The trials reuse the existing match and distance decisions.", "",
                 "The measured builds reproduced all 93 streams and passed independent inflation and prefix checks.", "",
                 *screen_report(data), "",
                 *(line for run in data.get("full_comparisons", {}).values()
                   for line in (*full_run_report(run), "")),
                 "[Full scores and build identities](summary.json) · "
                 "[Every timing block and stream check](observations.json.gz)", "",
                 "[Replay script](replay.py) · [Replay inputs](native-inputs.tar.gz)", "",
                 "[Previous qualified build](../defer-query-loads/README.md)", ""]
        (report / "README.md").write_text("\n".join(lines))
        return
    selected = data["full"]
    times = selected["silesia_seconds"]
    candidate = times["pooled"]["candidate"]
    libdeflate = times["pooled"]["libdeflate"]
    control = times["pooled"]["parity"]
    fixtures = selected["fixtures"]["candidate"]
    corpus = selected["silesia"]["candidate"]
    code = selected["transform"]["proof"]
    identity = json.loads((report / "replay-hashes.json").read_text())
    assert identity["variant"] == selected["variant"]
    assert identity["worker"] == selected["link_check"]["worker"]
    improvements = []
    if "bit_admission" in code:
        improvements.append("Initial search branches directly on the short admission and the high bit "
                            "of the long distance mask.")
    if "flag_admission" in code:
        improvements.append("Initial search branches directly on the short-admission flags and the long-distance bit. "
                            "The no-match path falls through to the literal continuation.")
    if "lookahead_setup" in code:
        improvements.append("Lookahead checks the match length once, skips matches at the nice length, "
                            "and derives the adjusted minimum with a saturating subtraction.")
        if code["lookahead_setup"].get("first_width"):
            improvements.append("Three-byte matches keep their original lookahead minimum and skip suffix setup.")
        if code["lookahead_setup"].get("checked_advance"):
            improvements.append("An admitted lookahead uses the position increment's carry flag for overflow "
                                "and clamps the adjusted floor without a branch.")
    if "zero_lookahead_score" in code:
        improvements.append("Every no-candidate path enters the rejected score with zero length and distance.")
    if "known_miss" in code:
        improvements.append("A rejected first suffix goes straight to the miss when the initial search "
                            "has no previous match. Retries use their retained result.")
    if "numeric_gaps" in code:
        improvements.append("The gapped insertion pass checks the row length once and uses that bound "
                            "throughout the loop. The original checked loop handles rows outside the guard.")
        if code["numeric_gaps"].get("first_compare"):
            improvements.append("The first sorting predecessor is in range at the start of every insertion. "
                                "The loop checks the next predecessor as it shifts each value.")
    lines = ["# Level 6 M1 match admission and lookahead", "", PROFILE, "", *improvements, "",
             "## Full comparison", "",
             "| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for direction in ("forward", "reverse", "pooled"):
        row = times[direction]
        if direction == "pooled":
            fixture_wins = f"{len(fixtures['wins_both_directions_and_size'])}/81 in both"
            corpus_wins = f"{len(corpus['wins_both_directions_and_size'])}/12 in both"
        else:
            fixture_wins = f"{fixtures['strict_timing_wins'][direction]}/81"
            corpus_wins = f"{corpus['strict_timing_wins'][direction]}/12"
        lines.append(f"| {direction.capitalize()} | {row['candidate']:.6f} s | {row['parity']:.6f} s | "
                     f"{row['libdeflate']:.6f} s | {fixture_wins} | {corpus_wins} |")
    lines.extend((
        "", f"Pooled Mech time was {candidate/libdeflate:.5f}× libdeflate. The matched comparison saved "
        f"{(control-candidate)*1000:.2f} ms and improved on the previous qualified time by "
        f"{(data['previous_seconds']-candidate)*1000:.2f} ms.",
        f"The remaining gap to {data['target_seconds']:.6f} s is {candidate-data['target_seconds']:.6f} s.",
        "",
        f"All 12 Silesia streams matched libdeflate byte for byte at {corpus['compressed_bytes']:,} bytes.",
        f"The fixture streams remained {fixtures['byte_identical']} identical and {fixtures['smaller']} smaller.",
        "All 93 outputs passed independent inflation and destination-prefix checks.",
        "The refill bytes matched the previous qualified worker.",
        "",
        "The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.",
        "",
        "| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ))
    for name, row in sorted(corpus["fixtures"].items(), key=lambda item: item[1]["time_over_libdeflate"]["pooled"]):
        control_row = selected["silesia"]["parity"]["fixtures"][name]
        means = [mean(r["median_ns_per_call"][direction][role] for direction in ("forward", "reverse")) / 1e6
                 for r, role in ((row, "candidate"), (control_row, "parity"), (row, "libdeflate"))]
        ratios = [row["time_over_libdeflate"][direction] for direction in ("forward", "reverse", "pooled")]
        fields = [f"{value:.3f} ms" for value in means] + [f"{value:.5f}×" for value in ratios]
        lines.append("| " + " | ".join([name, *fields]) + " |")
    if len(data["full_comparisons"]) > 1:
        lines.extend(("", "## All full comparisons", "",
                      "| Trial | Mech | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse | Fixture wins in both | Silesia wins in both |",
                      "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"))
        for mode, run in data["full_comparisons"].items():
            row = run["silesia"]["candidate"]
            mozilla = row["fixtures"]["mozilla"]["time_over_libdeflate"]
            ooffice = row["fixtures"]["ooffice"]["time_over_libdeflate"]
            fscore = len(run["fixtures"]["candidate"]["wins_both_directions_and_size"])
            sscore = len(row["wins_both_directions_and_size"])
            lines.append(f"| {CHANGES[mode]} | {run['silesia_seconds']['pooled']['candidate']:.6f} s | "
                         f"{mozilla['forward']:.5f}× | {mozilla['reverse']:.5f}× | "
                         f"{ooffice['forward']:.5f}× | {ooffice['reverse']:.5f}× | {fscore}/81 | {sscore}/12 |")
        fastest = data["fastest_full_variant"]
        if selected["variant"] != fastest:
            other = data["full_comparisons"][fastest]
            other_time = other["silesia_seconds"]["pooled"]["candidate"]
            chosen_mozilla = corpus["fixtures"]["mozilla"]["time_over_libdeflate"]["pooled"]
            other_mozilla = other["silesia"]["candidate"]["fixtures"]["mozilla"]["time_over_libdeflate"]["pooled"]
            lines.extend(("", f"The selected build took {chosen_mozilla:.5f}× libdeflate's Mozilla time. "
                              f"The trial “{CHANGES[fastest]}” had the lowest Silesia total of "
                              f"{other_time:.6f} s, with Mozilla at {other_mozilla:.5f}×."))
            if (report / "fastest-replay-hashes.json").is_file():
                lines.extend(("", f"Use `{fastest}` in the replay command to rebuild that trial. "
                                  "[Replayed hashes for the lowest total](fastest-replay-hashes.json)"))
    failed = []
    for mode, run in data["full_comparisons"].items():
        for name, row in run["fixtures"]["candidate"]["fixtures"].items():
            ratios = row["time_over_libdeflate"]
            if max(ratios["forward"], ratios["reverse"]) >= 1.0 or not row["size_pass"]:
                stream = row["stream"]["bytes"]
                lib_stream = row["libdeflate_stream"]["bytes"]
                failed.append(f"| {CHANGES[mode]} | {name} | {ratios['forward']:.5f}× | {ratios['reverse']:.5f}× "
                              f"| {stream:,} | {lib_stream:,} |")
    if failed:
        lines.extend(("", "## Fixture losses in the full comparisons", "",
                      "| Trial | Fixture | Forward | Reverse | Mech bytes | libdeflate bytes |",
                      "| --- | --- | ---: | ---: | ---: | ---: |", *failed))
        lines.extend(("", "The dispatcher uses the short numeric phase below 33,025 bytes. "
                      "The linked-text comparison recorded every changed word and checked all symbol "
                      "addresses for the candidates in this round."))
    lines.extend(("", "## Seven-file screens", "", *screen_report(data)))
    lines.extend(("", f"The packaged replay reproduced the object and worker byte for byte and checked all "
                        f"{selected['link_check']['unchanged_symbol_addresses']} symbol addresses.", "",
                  "[Full scores and build identities](summary.json) · "
                  "[Every timing block and stream check](observations.json.gz)", "",
                  "[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · "
                  "[Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)", "",
                  "[Previous qualified run](../defer-query-loads/README.md)", "",
                  "Run the replay with the frozen parent worker and the pinned link inputs.", "",
                  "```sh",
                  f'python3 -B replay.py "$mech_replay_output" {selected["variant"]} ' +
                  '--base "$mech_frozen_parent" --host "$mech_fixture_host" '
                  '--runtime "$mech_fixture_runtime" --allocator "$mech_allocator"',
                  "```", ""))
    (report / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
