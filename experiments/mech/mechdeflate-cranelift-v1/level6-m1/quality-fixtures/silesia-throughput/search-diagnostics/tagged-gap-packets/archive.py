"""Archive exact packet, position-list and short-writer Level 6 experiments."""

from gzip import compress
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
import tarfile
from textwrap import dedent


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    bench = lab.parent / "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1"
    output = bench / "quality-fixtures/silesia-throughput/search-diagnostics/tagged-gap-packets"
    helpers = run_path(str(root / "suffix-pairs/archive.py"))
    digest, read, screen = (helpers[name] for name in ("digest", "read", "screen"))
    mech = ("gap-links", "tagged-links", "fused-literal-tails")
    c = ("gap", "tag", "group", "dense-tail", "dense-snapshot", "late-snapshot")
    correctness = {}
    by_mode = {}
    for key in (
        "gap-tag-group-census",
        "dense-tail-dense-census",
        "dense-snapshot-snapshot-census",
        "late-snapshot-late-census",
        "gap-links-tagged-links",
        "fused-literal-tails",
    ):
        rows = correctness[key] = read(stage / f"verified-{key}.json")
        assert len(rows["silesia"]) == 12 and len(rows["fixtures"]) == 81
        for result in rows["silesia"].values():
            streams = result["streams"]
            assert all(stream == streams["libdeflate"] for stream in streams.values())
        for mode in set(rows["worker_sha256"]) & set((*mech, *c, "census", "dense-census", "snapshot-census", "late-census")):
            assert digest(stage / mode / "worker") == rows["worker_sha256"][mode]
            by_mode[mode] = rows
    assert len({row["fixture_index_sha256"] for row in correctness.values()}) == 1
    assert len({row["corpus_sha256"] for row in correctness.values()}) == 1

    observed, totals = {}, {}
    rows = []
    for mode in (*c, *mech):
        observed[mode], totals[mode] = screen(stage / f"{mode}-screen")
        observed_mode, measured = observed[mode], totals[mode]
        checks = by_mode[mode]
        reference = "incumbent" if mode in mech else "four-predecessors"
        assert observed_mode["pins"]["actor_sha256"] == {
            "libdeflate": checks["worker_sha256"]["libdeflate"],
            "candidate": checks["worker_sha256"][mode],
            "parity": checks["worker_sha256"][reference],
        }
        for name, timings in observed_mode["verified"].items():
            assert timings["candidate"] == checks["silesia"][name]["streams"][mode]
        fixture_streams = checks["fixtures"].values()
        if mode in mech:
            assert all(record[mode] == record["incumbent"] for record in fixture_streams)
            assert sum(record[mode] == record["libdeflate"] for record in fixture_streams) == 74
            assert sum(record[mode]["bytes"] < record["libdeflate"]["bytes"] for record in fixture_streams) == 7
        else:
            assert all(record[mode] == record["libdeflate"] for record in fixture_streams)
        elapsed = measured["pooled_seconds"]
        change = (measured["candidate_over_parity"] - 1) * 100
        rows.append(f"| {mode} | {elapsed['candidate']:.6f} s | {elapsed['parity']:.6f} s "
                    f"| {elapsed['libdeflate']:.6f} s | {measured['candidate_over_libdeflate']:.4f}× | {change:+.2f}% |")

    counts = by_mode["census"]["census_totals"]
    dense = by_mode["dense-census"]["census_totals"]
    snapshot = by_mode["snapshot-census"]["census_totals"]
    late = by_mode["late-census"]["census_totals"]
    for variant in (dense, snapshot, late):
        assert variant["ring_visits"] + variant["ordinary_visits"] == counts["visits"]
    for name, record in by_mode["census"]["silesia"].items():
        for mode in ("dense-census", "snapshot-census", "late-census"):
            measured = by_mode[mode]["silesia"][name]["counts"]
            assert measured["ring_visits"] + measured["ordinary_visits"] == record["counts"]["visits"]

    native = {mode: {
        **read(stage / mode / "inputs.json"),
        "canonical_sha256": digest(stage / mode / "program.mecb"),
        "native_object_sha256": digest(stage / mode / "native/program.o"),
        "worker_sha256": digest(stage / mode / "worker"),
    } for mode in mech}
    control = root / "neighbor-suffix-reuse/fused-single-literal"
    members = {
        "paired-mech/fragment.mec": control / "fragment.mec",
        "four-predecessors/hc_matchfinder.h": root / "reference-four-exact/lib/hc_matchfinder.h",
    }
    output.mkdir()
    for name in ("archive.py", "build-c.py", "build-dense.py", "build-mech.py", "fuse-literal-tails.py", "verify.py"):
        copy2(stage / name, output / name)
    for mode in (*c, "census", "dense-census", "snapshot-census", "late-census"):
        members[f"{mode}/hc_matchfinder.h"] = stage / mode / "lib/hc_matchfinder.h"
    for mode in mech:
        for name in ("fragment.mec", "compiler.mcfg", "program.mecb"):
            members[f"{mode}/{name}"] = stage / mode / name
    with tarfile.open(output / "source.tar.gz", "w:gz") as archive:
        for name, path in members.items():
            archive.add(path, arcname=name)
    summary = {
        "tagged_gap_census": counts,
        "dense_position_ring_census": dense,
        "query_snapshot_census": snapshot,
        "tail_snapshot_census": late,
        "timing": totals,
        "mech_worker_pins": native,
        "source_sha256": {name: digest(path) for name, path in members.items()},
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    raw = {"verification": correctness, "timing": observed}
    (output / "observations.json.gz").write_bytes(
        compress((json.dumps(raw, indent=2, sort_keys=True) + "\n").encode(), mtime=0)
    )

    total = counts["visits"]
    tag_rate = 100 * counts["rejects"] / total
    dense_rate = 100 * dense["ring_visits"] / total
    snapshot_rate = 100 * snapshot["ring_visits"] / total
    late_rate = 100 * late["ring_visits"] / total
    header = dedent(f"""\
        # Level 6 tagged gaps and position lists on Apple M1

        The C packet variants store relative predecessor gaps and use a
        spare bit for the fifth byte. The tag check can reject a candidate
        before loading its suffix. The group variant tests up to three
        tags together and preserves their original visit count.
        The census counted {counts['rejects']:,} rejections in {total:,}
        suffix visits ({tag_rate:.2f}%). The instrumented parser checked
        those rejections against the input bytes.

        The position-list variants keep ordered snapshots for buckets with
        nearby predecessors. The first refreshes the list during history
        insertion and served {dense['ring_visits']:,} suffix visits
        ({dense_rate:.2f}%) from the list. The query-only variant catches
        up from the latest four predecessors and served {snapshot['ring_visits']:,}
        visits ({snapshot_rate:.2f}%). It recorded {snapshot['ring_updates']:,}
        position updates, compared with {dense['ring_updates']:,}
        for the insertion-time variant. The last variant waits until
        the suffix search needs the list. It recorded {late['ring_updates']:,}
        updates and served {late['ring_visits']:,} visits ({late_rate:.2f}%).
        All three parsers retained the same total suffix visit count.

        The native Mech gap variants use the existing halfword history
        rows. The tagged variant uses the saved bit before checking a
        suffix word. The literal-tail writer tries to pack two or three
        literals with their following code in one accumulator update.

        Every trial reproduced its paired control's 81 fixture streams
        and all 12 pinned Silesia streams after independent inflation and
        destination-prefix checks. The native workers preserved the
        74 byte-identical and seven smaller fixture streams.

        The paired screens used all six actor orders on dickens, mozilla,
        nci, webster, and x-ray in each traversal. Machine load varied
        during the screens. For example, the reverse webster libdeflate
        median in the gap-links screen was 626.5 ms, compared with
        416.2 ms forward in the C gap screen. Raw records retain both
        traversals. The C rows pair with the exact four-predecessor
        comparator. The Mech rows pair with the qualified fused writer.

        | Candidate | Candidate time | Paired control | libdeflate | Candidate / libdeflate | Change vs paired control |
        | --- | ---: | ---: | ---: | ---: | ---: |
        """)
    links = dedent("""\

        [Raw observations and every verified stream](observations.json.gz) ·
        [Summary and build pins](summary.json) ·
        [Sources, canonical programs, and settings](source.tar.gz) ·
        [Qualified Mech baseline](../neighbor-suffix-reuse/README.md)
        """)
    (output / "README.md").write_text(header + "\n".join(rows) + "\n" + links)
    print(output)
    print("\n".join(rows))


if __name__ == "__main__":
    main()
