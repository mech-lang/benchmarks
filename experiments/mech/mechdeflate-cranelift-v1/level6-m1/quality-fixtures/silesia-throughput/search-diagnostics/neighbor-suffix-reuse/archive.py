"""Save the raw observations and sources for exact-output Level 6 trials."""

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
    evidence = lab.parent / "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1"
    output = evidence / "quality-fixtures/silesia-throughput/search-diagnostics/neighbor-suffix-reuse"
    helpers = run_path(str(root / "suffix-pairs/archive.py"))
    screen, read, digest = (helpers[name] for name in ("screen", "read", "digest"))
    mech = ("admitted-lookahead", "fused-single-literal")
    caches = ("cache-10", "cache-15")
    correctness = {}
    for name in ("census", "cache-10-cache-12-cache-15", *mech):
        checked = correctness[name] = read(stage / f"verified-{name}.json")
        assert len(checked["fixtures"]) == 81 and len(checked["silesia"]) == 12
        for result in checked["silesia"].values():
            streams = result["streams"]
            assert all(stream == streams["libdeflate"] for stream in streams.values())
    counts = correctness["census"]["census_totals"]
    assert 0 < counts["same_start"] < counts["covered"] < counts["mismatches"] < counts["visits"]
    assert sum(result["counts"]["covered"] for result in correctness["census"]["silesia"].values()) == counts["covered"]

    control = read(root / "latest-qualified.json")
    compiled = {name: {
        "canonical_sha256": digest(stage / name / "program.mecb"),
        "object_sha256": digest(stage / name / "native/program.o"),
        "worker_sha256": digest(stage / name / "worker"),
        "settings_sha256": digest(stage / name / "compiler.mcfg"),
        "fragment_sha256": digest(stage / name / "fragment.mec"),
    } for name in mech}
    assert all(compiled[name]["settings_sha256"] == digest(Path(control["artifact"]) / "compiler.mcfg")
               for name in mech)
    observations = {}
    timings = {}
    sizes = []
    timing_sets = {"admitted-lookahead": "admitted-screen",
                   "fused-single-literal": "fused-single-literal-screen",
                   **{name: f"{name}-screen" for name in caches}}
    for name, screen_name in timing_sets.items():
        observations[name], timings[name] = screen(stage / screen_name)
        timing = timings[name]
        assert len(timing["files"]) == 5
        checked = correctness[name] if name in mech else correctness["cache-10-cache-12-cache-15"]
        paired = "incumbent" if name in mech else "four-predecessors"
        timing["control"] = paired
        assert observations[name]["pins"]["actor_sha256"] == {
            "libdeflate": checked["worker_sha256"]["libdeflate"],
            "candidate": checked["worker_sha256"][name],
            "parity": checked["worker_sha256"][paired],
        }
        for name_on_disk, verified in observations[name]["verified"].items():
            assert verified["candidate"] == checked["silesia"][name_on_disk]["streams"][name]
        if name in mech:
            assert compiled[name]["worker_sha256"] == checked["worker_sha256"][name]
            rows = checked["fixtures"].values()
            assert sum(row[name] == row["libdeflate"] for row in rows) == 74
            assert sum(row[name]["bytes"] < row["libdeflate"]["bytes"] for row in rows) == 7
        totals = timing["pooled_seconds"]
        change = 100 * (timing["candidate_over_parity"] - 1)
        sizes.append(f"| {name} | {totals['candidate']:.6f} s | {totals['parity']:.6f} s "
                     f"| {totals['libdeflate']:.6f} s | {timing['candidate_over_libdeflate']:.4f}× | {change:+.2f}% |")

    checks = run_path(str(lab / "quality-round/archive-huffman-and-probe-trials.py"))
    fixture_run = checks["observations"](stage / "fused-full")
    silesia_run = checks["observations"](stage / "fused-holdout")
    fixture_score = checks["strict_score"](fixture_run, "candidate")
    silesia_score = checks["strict_score"](silesia_run, "candidate")
    timing_pins = correctness["fused-single-literal"]["worker_sha256"]
    for run, size, blocks in ((fixture_run, 81, 18), (silesia_run, 12, 6)):
        assert run["pins"]["cycles"] == 3
        assert run["pins"]["actor_sha256"]["candidate"] == timing_pins["fused-single-literal"]
        assert run["pins"]["actor_sha256"]["libdeflate"] == timing_pins["libdeflate"]
        assert len(run["verified"]) == size
        for direction in ("forward", "reverse"):
            assert run[direction].keys() == run["verified"].keys()
            assert all(len(row["blocks"]) == blocks for row in run[direction].values())
    assert all(row["candidate"] == row["incumbent"] for row in fixture_run["verified"].values())
    assert fixture_run["pins"]["actor_sha256"]["incumbent"] == timing_pins["incumbent"]
    assert fixture_score["byte_identical"] == 74 and fixture_score["smaller"] == 7
    assert silesia_score["byte_identical"] == 12
    assert silesia_score["compressed_bytes"] == 67509984
    elapsed = silesia_run["summary"]["sum_mean_of_direction_medians_seconds"]
    for actor, seconds in elapsed.items():
        computed = sum(silesia_run[direction][name]["median_ns_per_call"][actor]
                       for direction in ("forward", "reverse") for name in silesia_run["verified"]) / 2e9
        assert abs(seconds - computed) < 1e-12
    assert digest(stage / "fused-replay/program.o") == compiled["fused-single-literal"]["object_sha256"]
    assert digest(stage / "fused-replay/worker") == compiled["fused-single-literal"]["worker_sha256"]
    ratio = elapsed["candidate"] / elapsed["libdeflate"]
    wins = fixture_score["strict_timing_wins"]
    silesia_wins = silesia_score["strict_timing_wins"]
    promote = wins == {"forward": 81, "reverse": 81} and elapsed["candidate"] < control["candidate_seconds"]
    losing_fixtures = [name for name, row in fixture_score["fixtures"].items()
                       if max(row["time_over_libdeflate"][direction] for direction in ("forward", "reverse")) >= 1]
    qualification = {
        "fixture_score": fixture_score,
        "silesia_score": silesia_score,
        "silesia_times_seconds": elapsed,
        "silesia_candidate_over_libdeflate": ratio,
        "fixture_losses": losing_fixtures,
        "replay_byte_identical": True,
        "promoted": promote,
        "target_seconds": control["target_seconds"],
    }
    output.mkdir()
    for name in ("archive.py", "build-c.py", "build-mech.py", "verify.py", "fuse-single-literal.py"):
        copy2(stage / name, output / name)
    c_base = root / "reference-four-exact"
    paths = {
        Path("reference-four-exact/lib") / name: c_base / "lib" / name
        for name in ("hc_matchfinder.h", "deflate_compress.c")
    }
    paths.update({
        Path(mode) / name: stage / mode / name
        for mode in ("census", "cache-10", "cache-12", "cache-15")
        for name in ("lib/hc_matchfinder.h", "lib/deflate_compress.c")
    })
    paths.update({
        Path(mode) / name: stage / mode / name for mode in mech
        for name in ("fragment.mec", "compiler.mcfg", "program.mecb")
    })
    paths[Path("qualified-fragment.mec")] = Path(control["source"])
    with tarfile.open(output / "source.tar.gz", "w:gz") as archive:
        for arcname, path in paths.items():
            archive.add(path, arcname=arcname)

    summary = {
        "silesia_suffix_counts": counts,
        "comparison": timings,
        "full_fused_writer_comparison": qualification,
        "mech_worker_pins": compiled,
        "compiler_driver_sha256": digest(Path(control["compiler_driver"])),
        "source_sha256": {str(name): digest(path) for name, path in paths.items()},
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    raw = {"verification": correctness, "timing": observations,
           "full_fused_writer": {"fixtures": fixture_run, "silesia": silesia_run}}
    (output / "observations.json.gz").write_bytes(
        compress((json.dumps(raw, indent=2, sort_keys=True) + "\n").encode(), mtime=0)
    )
    share = 100 * counts["covered"] / counts["visits"]
    preamble = dedent(f"""\
        # Level 6 suffix reuse and single-literal writing on Apple M1

        The reference census found {counts['covered']:,} of {counts['visits']:,}
        suffix comparisons ({share:.2f}%) that a previously observed mismatch at
        the same backward distance can rule out. Of those, {counts['same_start']:,}
        used the same suffix start. The rest used a shifted four-byte window.
        The census still performed and checked every comparison. The exact
        C cache stores the position of the last mismatching byte with a
        distance tag. It checks the input bytes on a cache miss.

        The admitted-lookahead Mech variant carries a known live suffix
        into the first search when the lazy comparison keeps its original
        length floor. A raised floor uses the ordinary search. The
        fused-single-literal Mech variant emits a one-byte literal gap
        together with its following code in one accumulator update.

        All trial workers passed independent inflation and destination-prefix
        checks on the 81 fixtures and 12 Silesia files. Both Mech workers
        preserved the incumbent's 81 streams, with 74 matching libdeflate
        and seven smaller. All Silesia streams matched pinned libdeflate.
        [Qualified Mech build](../../window-suffix-monotone/README.md)

        The timing screens covered dickens, mozilla, nci, webster, and x-ray.
        Each traversal used all six actor orders. The totals average both
        sums of per-file medians. The C screens paired with the exact
        four-predecessor diagnostic. The Mech screens paired with qualified
        Mech. The 4,096-entry C cache was checked for stream correctness.

        | Candidate | Candidate time | Paired control | libdeflate | Candidate / libdeflate | Change vs paired control |
        | --- | ---: | ---: | ---: | ---: | ---: |
        """)
    links = dedent("""\

        [All timing blocks and verification](observations.json.gz) ·
        [Timing summary and build pins](summary.json) ·
        [Sources, canonical programs, and compiler settings](source.tar.gz)
        """)
    fixtures_msg = ", ".join(losing_fixtures)
    fixture_loss_note = f"\nFixture losses were {fixtures_msg}.\n" if fixtures_msg else ""
    gap = elapsed["candidate"] - control["target_seconds"]
    full = dedent(f"""\

        ## Full fused-writer comparison

        The writer won {wins["forward"]}/81 fixtures forward and
        {wins["reverse"]}/81 in reverse. Silesia took
        {elapsed["candidate"]:.6f} s against {elapsed["libdeflate"]:.6f} s for
        libdeflate ({ratio:.4f}×), with {silesia_wins["forward"]}/12 and
        {silesia_wins["reverse"]}/12 timing wins. The 12 streams totaled
        67,509,984 bytes and matched libdeflate byte for byte.
        The run remains {gap:.6f} s above the 1.069 s target.
        The saved canonical program, compiler settings, and fixture link
        inputs rebuilt the native object and worker byte for byte.
        """)
    (output / "README.md").write_text(preamble + "\n".join(sizes) + "\n" + full + fixture_loss_note + links)
    if promote:
        current = control | {
            "qualified_report": str((output / "README.md").resolve()),
            "candidate_seconds": elapsed["candidate"],
            "source": str((stage / "fused-single-literal/fragment.mec").resolve()),
            "worker": str((stage / "fused-single-literal/worker").resolve()),
            "artifact": str((stage / "fused-single-literal").resolve()),
            "fixture_run": str((stage / "fused-full").resolve()),
            "silesia_run": str((stage / "fused-holdout").resolve()),
        }
        checkpoint = root / "latest-qualified.json"
        assert read(checkpoint) == control
        replacement = checkpoint.with_suffix(".pending")
        replacement.write_text(json.dumps(current, indent=2) + "\n")
        replacement.replace(checkpoint)
    print(output)
    for entry in sizes:
        print(entry)
    print("Full comparison", wins, elapsed, ratio, "promoted", promote,
          "fixture losses", losing_fixtures)


if __name__ == "__main__":
    main()
