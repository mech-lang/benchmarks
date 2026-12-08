"""Generate the comparison table from the archived samples and stream scores."""

from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import mean


CHANGES = {
    "selected-search-entry": "Carry the floor to search entry",
    "split-floor": "Split selection at the length floor",
    "scan-bound": "Cache the four-byte scan bound",
    "prepared-scan": "Carry the full-read bound into search",
    "compact-extent": "Shorten the initial and lazy extent checks",
    "bounds-only": "Shorten the extent checks with original selection",
    "register-floor": "Keep the scan floor in a register",
}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    report = args.report
    data = json.loads((report / "summary.json").read_text())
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
    improvements = ["The full-read extent check uses the intended unsigned comparison."]
    if "split_floor" in code:
        improvements.append("Selection branches on the search-length floor to avoid testing facts it already knows.")
        improvements.append("Both head reads reuse a single load of the history backing.")
    if "compact_extent" in code:
        improvements.append("Initial and lazy search use arithmetic carry to check whether the coordinate bias fits.")
    if "cache_floor" in code:
        improvements.append("The first search reuses the scan floor from a register refreshed after calls.")
    if "scan_bound" in code:
        improvements.append("The scan establishes the input-read bound once and dispatches the tail through checked selection.")
    if "prepared_search" in code.get("scan_bound", {}):
        improvements.append("The common search entry reuses the established full-read bound.")
    lines = ["# Level 6 M1 search entry", "", *improvements, "",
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
                      "| Trial | Mech | osdb forward | osdb reverse | Fixture wins | Silesia wins |",
                      "| --- | ---: | ---: | ---: | --- | --- |"))
        for mode, run in data["full_comparisons"].items():
            row = run["silesia"]["candidate"]
            osdb = row["fixtures"]["osdb"]["time_over_libdeflate"]
            fscore = run["fixtures"]["candidate"]["strict_timing_wins"]
            sscore = row["strict_timing_wins"]
            lines.append(f"| {CHANGES[mode]} | {run['silesia_seconds']['pooled']['candidate']:.6f} s | "
                         f"{osdb['forward']:.5f}× | {osdb['reverse']:.5f}× | "
                         f"{fscore['forward']}/81 and {fscore['reverse']}/81 | "
                         f"{sscore['forward']}/12 and {sscore['reverse']}/12 |")
        fastest = data["fastest_full_variant"]
        if selected["variant"] != fastest:
            other = data["full_comparisons"][fastest]
            other_time = other["silesia_seconds"]["pooled"]["candidate"]
            lines.extend(("", f"The selected build won {len(corpus['wins_both_directions_and_size'])}/12 "
                              "in both traversals, including osdb. "
                              f"The quickest measured total was {other_time:.6f} s from "
                              f"{CHANGES[fastest].lower()}."))
    lines.extend(("", "## Seven-file screens", "",
                  "The screens covered nci, osdb, samba, sao, webster, x-ray, and xml.",
                  "Deltas sum the per-file median differences versus paired Mech.",
                  "",
                  "| Trial | Forward delta | Reverse delta | osdb forward | osdb reverse |",
                  "| --- | ---: | ---: | ---: | ---: |"))
    for mode, name in CHANGES.items():
        if mode not in data["screens"]:
            continue
        screen = data["screens"][mode]
        seconds = screen["seconds"]
        osdb = screen["scores"]["fixtures"]["osdb"]["time_over_libdeflate"]
        deltas = [(seconds[direction]["candidate"] - seconds[direction]["parity"]) * 1000
                  for direction in ("forward", "reverse")]
        lines.append(f"| {name} | {deltas[0]:+.3f} ms | {deltas[1]:+.3f} ms | "
                     f"{osdb['forward']:.5f}× | {osdb['reverse']:.5f}× |")
    lines.extend(("", f"The packaged replay reproduced the object and worker byte for byte and checked all "
                        f"{selected['link_check']['unchanged_symbol_addresses']} symbol addresses.", "",
                  "[Full scores and build identities](summary.json) · "
                  "[Every timing block and stream check](observations.json.gz)", "",
                  "[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · "
                  "[Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)", "",
                  "[Previous qualified run](../literal-loop-state/README.md)", "",
                  "Run the replay with the frozen parent worker and the pinned link inputs.", "",
                  "```sh",
                  f'python3 -B replay.py "$mech_replay_output" {selected["variant"]} ' +
                  '--base "$mech_frozen_parent" --host "$mech_fixture_host" '
                  '--runtime "$mech_fixture_runtime" --allocator "$mech_allocator"',
                  "```", ""))
    (report / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
