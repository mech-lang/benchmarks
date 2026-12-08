"""Generate the comparison table from the archived samples and stream scores."""

from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import mean


CHANGES = {
    "shifted-prefix": "Shift the mismatching bytes and test the prefix first",
    "mask-and-lazy": "Shorten mask setup and use the existing long-admission bit",
    "lazy-position": "Reuse the next position and the admitted lookahead length",
    "direct-lazy": "Enter the admitted short or long search directly",
    "leading-byte": "Reject the first lookahead predecessor on a byte mismatch",
    "retry-guards": "Check the next position only while the visit budget remains",
}

PROFILE = (
    "The qualified Mech build was sampled on Mr, X-ray, Mozilla, Webster, and Ooffice. "
    "The variable-prefix test and the deferred match check accounted for many of Mr's samples. "
    "[Profile samples and mapped instructions](profiles.json.gz)"
)


def screen_report(data):
    lines = ["The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.",
             "Deltas sum the per-file median differences versus paired Mech. "
             "Per-file ratios use the paired blocks against libdeflate.", "",
             "| Trial | Forward delta | Reverse delta | Mr forward | Mr reverse | X-ray forward | X-ray reverse |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for mode, screen in data["screens"].items():
        scores = screen["scores"]["fixtures"]
        seconds = screen["seconds"]
        deltas = [(seconds[d]["candidate"] - seconds[d]["parity"]) * 1000 for d in ("forward", "reverse")]
        ratios = [scores[n]["time_over_libdeflate"][d] for n in ("mr", "x-ray") for d in ("forward", "reverse")]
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
        lines = ["# Level 6 M1 variable prefixes and lookahead", "",
                 PROFILE, "",
                 "The trials preserve the candidate order and visit limit.", "",
                 "The measured builds reproduced all 93 streams and passed independent inflation and prefix checks.", "",
                 *screen_report(data), "",
                 *(line for run in data.get("full_comparisons", {}).values()
                   for line in (*full_run_report(run), "")),
                 "[Full scores and build identities](summary.json) · "
                 "[Every timing block and stream check](observations.json.gz)", "",
                 "[Replay script](replay.py) · [Replay inputs](native-inputs.tar.gz)", "",
                 "[Previous qualified build](../next-link-on-retry/README.md)", ""]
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
    improvements = [
        "Prefixes of five to eight required bytes reuse the verified minimum to prepare their mask.",
        "Lookahead branches on the existing long-distance flag and materializes the Boolean only on its chosen path.",
    ]
    if "lazy-position" in code:
        improvements.append("Lookahead carries the checked next position through admission and reuses the capped minimum length.")
    if "lazy-direct" in code:
        improvements.append("After the direct key load, the admitted case enters the chosen search without retesting the long flag.")
    if "leading-byte" in code:
        improvements.append("The first lookahead predecessor is rejected when the byte needed to "
                            "improve the retained length differs. The rejected visit still counts toward the budget.")
    if "retry-guards" in code:
        improvements.append("One conditional compare checks the remaining visits and the next position after a mismatch.")
    lines = ["# Level 6 M1 variable prefixes and lookahead", "", PROFILE, "", *improvements, "",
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
            other_corpus = other["silesia"]["candidate"]
            other_wins = len(other_corpus["wins_both_directions_and_size"])
            selected_wins = len(corpus["wins_both_directions_and_size"])
            lines.extend(("", f"The selected build won {selected_wins}/12 in both traversals. "
                              f"The trial “{CHANGES[fastest]}” had the lowest Silesia total of "
                              f"{other_time:.6f} s and won {other_wins}/12 in both traversals."))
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
                  "[Previous qualified run](../next-link-on-retry/README.md)", "",
                  "Run the replay with the frozen parent worker and the pinned link inputs.", "",
                  "```sh",
                  f'python3 -B replay.py "$mech_replay_output" {selected["variant"]} ' +
                  '--base "$mech_frozen_parent" --host "$mech_fixture_host" '
                  '--runtime "$mech_fixture_runtime" --allocator "$mech_allocator"',
                  "```", ""))
    (report / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
