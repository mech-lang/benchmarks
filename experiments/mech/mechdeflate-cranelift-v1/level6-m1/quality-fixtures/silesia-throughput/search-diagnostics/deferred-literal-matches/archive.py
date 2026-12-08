"""Archive the delayed short-match trials and their matched timing screens."""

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
    ev = lab.parent / "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1"
    output = ev / "quality-fixtures/silesia-throughput/search-diagnostics/deferred-literal-matches"
    helpers = run_path(str(root / "suffix-pairs/archive.py"))
    read, digest, screen = (helpers[name] for name in ("read", "digest", "screen"))

    verification = {}
    sizes = {}
    by_mode = {}
    fixture_count = 81
    silesia_count = 12
    for path in sorted(stage.glob("verified-*.json")):
        checked = verification[path.stem] = read(path)
        assert len(checked["silesia"]) == silesia_count
        assert len(checked["fixtures"]) == fixture_count
        roles = checked["size_totals"].keys() - {"libdeflate", "shallow"}
        for mode in roles:
            by_mode[mode] = checked
            streams = checked["silesia"].values()
            fixture_streams = checked["fixtures"].values()
            total = checked["size_totals"][mode]
            assert digest(stage / mode / "worker") == checked["worker_sha256"][mode]
            sizes[mode] = {
                "bytes": total,
                "bytes_over_libdeflate": total - checked["size_totals"]["libdeflate"],
                "silesia_files_at_or_below_libdeflate": sum(
                    row[mode]["bytes"] <= row["libdeflate"]["bytes"] for row in streams
                ),
                "fixture_streams_changed_from_shallow": sum(
                    row[mode] != row["shallow"] for row in fixture_streams
                ),
                "census": checked["census_totals"].get(mode),
            }
    modes = ("three", "short", "partial", "recent", "shared-four", "shared-two", "shared-only")
    assert set(modes) == sizes.keys()
    expected_pins = {kind: {row[kind] for row in verification.values()}
                     for kind in ("corpus_sha256", "fixture_index_sha256")}
    assert all(len(hashes) == 1 for hashes in expected_pins.values())

    observations = {}
    timing = {}
    for candidate, control in (("recent", "shallow"), ("shared-four", "recent")):
        history, totals = screen(stage / f"{candidate}-timing")
        observations[candidate] = history
        timing[candidate] = totals | {"paired_worker": control}
        pins = by_mode[candidate]["worker_sha256"] | by_mode["recent"]["worker_sha256"]
        assert history["pins"]["actor_sha256"] == {
            "candidate": pins[candidate], "parity": pins[control], "libdeflate": pins["libdeflate"],
        }
        for name, record in history["verified"].items():
            assert record == {
                "candidate": by_mode[candidate]["silesia"][name][candidate],
                "parity": by_mode["recent"]["silesia"][name][control],
                "libdeflate": by_mode[candidate]["silesia"][name]["libdeflate"],
            }

    baseline = root / "shared-history-packets/paired3"
    source_members = [
        (path, Path("shared-history-packets/paired3") / path.relative_to(baseline))
        for path in sorted((baseline / "lib").rglob("*"))
        if path.is_file()
    ]
    source_members.extend((baseline / name, Path("shared-history-packets/paired3") / name)
                          for name in ("deploy.h", "libdeflate.h", "common_defs.h"))
    source_members.extend((root / name, Path(name)) for name in
                          ("shared-history-packets/build.py", "prototype-lazy-literal-cost.py", "screen.py"))
    for mode in modes:
        for name in ("lib/hc_matchfinder.h", "lib/deflate_compress.c"):
            source_members.append((stage / mode / name, Path("deferred-literal-matches") / mode / name))

    output.mkdir()
    scripts = ("archive.py", "build-c.py", "build-partial-c.py", "build-shared-c.py", "verify-c.py")
    for name in scripts:
        copy2(stage / name, output / name)
    with tarfile.open(output / "source.tar.gz", "w:gz") as archive:
        for source, name in source_members:
            archive.add(source, arcname=str(name))

    summary = {
        "fixtures_verified_per_mode": fixture_count,
        "silesia_files_verified_per_mode": silesia_count,
        "silesia_shallow_bytes": by_mode["recent"]["size_totals"]["shallow"],
        "silesia_libdeflate_bytes": by_mode["recent"]["size_totals"]["libdeflate"],
        "silesia_sizes": sizes,
        "comparisons": timing,
        "sources_sha256": {str(name): digest(source) for source, name in source_members},
    }
    structured = {"summary.json": summary, "observations.json.gz": {
        "verification": verification,
        "timing": observations,
    }}
    for name, record in structured.items():
        data = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
        (output / name).write_bytes(compress(data, mtime=0) if name.endswith(".gz") else data)

    size_rows = []
    for mode in modes:
        row = sizes[mode]
        size_rows.append(f"| {mode} | {row['bytes']:,} | +{row['bytes_over_libdeflate']:,} "
                         f"| {row['silesia_files_at_or_below_libdeflate']}/12 |")
    time_rows = []
    for mode, row in timing.items():
        pooled = row["pooled_seconds"]
        change = (row["candidate_over_parity"] - 1) * 100
        time_rows.append(f"| {mode} | {len(row['files'])} | {pooled['candidate']:.6f} s "
                         f"| {pooled['parity']:.6f} s | {pooled['libdeflate']:.6f} s "
                         f"| {row['candidate_over_libdeflate']:.4f}× | {change:+.2f}% |")

    intro = dedent("""\
        # Level 6 delayed short-copy diagnostics on Apple M1

        These C prototypes try to turn short runs of literals into copies
        without displacing any regular match chosen by the parser. The history
        lookup reuses the two preceding positions in the three-byte bucket.
        The best size, recent, also tests the previous distance after a
        short gap and emits profitable prefixes of pending copies.

        The paired shallow worker produced 67,959,054 Silesia bytes.
        Recent replaced 187,863 literals with 60,497 copies and saved
        18,038 bytes. The recent output was 431,032 bytes over the
        libdeflate total. X-ray was the single file at or below libdeflate.
        The shared variants use extra tags under the four-byte hash
        to replace independent five-byte lookups.

        Every worker passed independent inflation and destination-prefix
        checks on all 81 fixtures and all 12 Silesia files. The qualified
        Mech worker remains the 2.833 s build.
        [Qualified Mech evidence](../../window-suffix-monotone/README.md)

        | C candidate | Silesia bytes | Bytes over libdeflate | Files at or below libdeflate |
        | --- | ---: | ---: | ---: |
        """)
    timings = dedent("""\

        Each timing screen used six actor orders in each traversal. The
        totals average the two sums of per-file medians. Recent was paired
        with the shallow worker on all 12 files. Shared-four was paired
        with recent on dickens, mozilla, nci, webster, and x-ray.

        | C candidate | Files | Candidate | Paired worker | libdeflate | Candidate / libdeflate | Change vs paired worker |
        | --- | ---: | ---: | ---: | ---: | ---: | ---: |
        """)
    links = dedent("""\

        [Per-file streams and raw timing blocks](observations.json.gz) ·
        [Summary and source hashes](summary.json) ·
        [C sources and build inputs](source.tar.gz) ·
        [Verification driver](verify-c.py)
        """)
    report = intro + "\n".join(size_rows) + "\n" + timings + "\n".join(time_rows) + "\n" + links
    (output / "README.md").write_text(report)
    print(output)
    for row in time_rows:
        print(row)


if __name__ == "__main__":
    main()
