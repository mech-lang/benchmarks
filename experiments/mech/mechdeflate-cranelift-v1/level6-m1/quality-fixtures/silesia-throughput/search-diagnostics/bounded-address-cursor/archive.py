"""Archive the exact cursor and call-aware native register-cache trials."""

from difflib import unified_diff
from gzip import compress
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
import tarfile
from subprocess import check_output
from textwrap import dedent


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    ev = lab.parent / "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1"
    target = ev / "quality-fixtures/silesia-throughput/search-diagnostics/bounded-address-cursor"
    tools = run_path(str(root / "suffix-pairs/archive.py"))
    read, screen, digest = (tools[key] for key in ("read", "screen", "digest"))
    controls = read(stage / "compiler-control/pins.json")
    assert controls["object_identical"] and controls["worker_identical"]
    profiled_control = read(stage / "profiled-control/pins.json")
    assert profiled_control == controls

    checks = {}
    by_mode = {}
    cases = ("prefix-cursor-suffix-cursor", "mirrors", "profiled-mirrors")
    modes = ("prefix-cursor", "suffix-cursor", "mirrors", "profiled-mirrors")
    for name in cases:
        data = checks[name] = read(stage / f"verified-{name}.json")
        assert len(data["fixtures"]) == 81 and len(data["silesia"]) == 12
        for case in data["silesia"].values():
            streams = case["streams"]
            assert all(v == streams["libdeflate"] for v in streams.values())
        for mode in set(modes) & data["worker_sha256"].keys():
            assert data["worker_sha256"][mode] == digest(stage / mode / "worker")
            assert data["worker_sha256"]["incumbent"] == controls["worker_sha256"]
            assert all(row[mode] == row["incumbent"] for row in data["fixtures"].values())
            assert sum(row[mode] == row["libdeflate"] for row in data["fixtures"].values()) == 74
            assert sum(row[mode]["bytes"] < row["libdeflate"]["bytes"] for row in data["fixtures"].values()) == 7
            by_mode[mode] = data

    observations, results = {}, {}
    table = []
    for mode in modes:
        observations[mode], results[mode] = screen(stage / f"{mode}-screen")
        assert observations[mode]["pins"]["actor_sha256"] == {
            "candidate": by_mode[mode]["worker_sha256"][mode],
            "parity": controls["worker_sha256"],
            "libdeflate": by_mode[mode]["worker_sha256"]["libdeflate"],
        }
        for name, streams in observations[mode]["verified"].items():
            assert streams["candidate"] == by_mode[mode]["silesia"][name]["streams"][mode]
        row = results[mode]
        times = row["pooled_seconds"]
        delta = 100 * (row["candidate_over_parity"] - 1)
        table.append(f"| {mode} | {times['candidate']:.6f} s | {times['parity']:.6f} s "
                     f"| {times['libdeflate']:.6f} s | {row['candidate_over_libdeflate']:.4f}× | {delta:+.2f}% |")

    target.mkdir()
    sources = {
        "qualified-source.mec": root / "neighbor-suffix-reuse/fused-single-literal/fragment.mec",
        "qualified-settings.mcfg": root / "neighbor-suffix-reuse/fused-single-literal/compiler.mcfg",
        "qualified-program.mecb": root / "neighbor-suffix-reuse/fused-single-literal/program.mecb",
    }
    for mode in modes[:2]:
        for name in ("fragment.mec", "program.mecb", "compiler.mcfg", "build-pins.json"):
            sources[f"{mode}/{name}"] = stage / mode / name
    for name in ("witness.log", "witness-profiled.log", "mirror-witness.rs", "call-path-witness.rs.in",
                 "ranked-stack-reloads.json", "scratch-archive-map.json"):
        sources[name] = stage / name
    for mode in modes[2:]:
        for name in ("pins.json", "settings.txt"):
            sources[f"{mode}/{name}"] = stage / mode / name
    sources["compiler-control/pins.json"] = stage / "compiler-control/pins.json"
    sources["profiled-control/pins.json"] = stage / "profiled-control/pins.json"
    for folder in ("cache-plans", "profiled-mirrors-plans"):
        for path in sorted((stage / folder).glob("*.txt")):
            if "rewritten_moves=0" not in path.read_text():
                sources[f"{folder}/{path.name}"] = path
    for path in sorted((stage / "mech").glob("*.sample.txt")):
        sources[f"samples/{path.name}"] = path
    sources["samples/pins.json"] = stage / "mech/pins.json"
    with tarfile.open(target / "source-and-samples.tar.gz", "w:gz") as archive:
        for name, path in sources.items():
            archive.add(path, arcname=name)
    for name in ("archive.py", "build-mech.py", "verify.py", "build-compiler.py", "check-mirrors.py",
                 "emit-mirrors.py", "profile-current.py", "map-current.py", "rank-stack-reads.py"):
        copy2(stage / name, target / name)

    patch = []
    repo = lab.parent / "compiler"
    revision = (root / "monotone-window-compiler/source-revision.txt").read_text().strip()
    for name in ("src/ir/function.rs", "src/isa/aarch64/fp_spill_cache.rs", "src/isa/aarch64/mod.rs"):
        path = f"vendor/cranelift-codegen/{name}"
        initial = check_output(["git", "show", f"{revision}:{path}"], cwd=repo, text=True)
        new = stage / "cranelift-codegen" / name
        patch.extend(unified_diff(initial.splitlines(True), new.read_text().splitlines(True),
                                  f"a/{path}", f"b/{path}"))
    pinned = root / "monotone-window-compiler/src"
    for name in ("native_artifact/program/compact/emit.rs", "native_artifact/program/compact/phase_layout.rs"):
        old, new = pinned / name, stage / "gpu" / name
        patch.extend(unified_diff(old.read_text().splitlines(True), new.read_text().splitlines(True),
                                  f"a/hosts/gpu/src/{name}", f"b/hosts/gpu/src/{name}"))
    (target / "call-path-spill-cache.patch").write_text("".join(patch))

    summary = {
        "timing": results,
        "control_pins": controls,
        "profiled_control_pins": profiled_control,
        "compiler_source_revision": revision,
        "observations": {"correctness_fixture_count": 81, "correctness_silesia_count": 12,
                         "full_speed_qualification": "separate from five-file screens"},
        "source_sha256": {name: digest(path) for name, path in sources.items()},
    }
    (target / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    raw = {"verification": checks, "timing": observations}
    (target / "observations.json.gz").write_bytes(compress(
        (json.dumps(raw, indent=2, sort_keys=True) + "\n").encode(), mtime=0
    ))

    header = dedent("""\
        # Level 6 address cursors and register caching on Apple M1

        The cursor variants carry one input offset across the
        predecessor walk. Both candidate addresses stay in the input
        window while each predecessor gap moves the cursor backwards.
        The compiler changes use otherwise unallocated caller-saved
        FP registers to mirror private integer spills. The original
        stack stores remain in place. The compiler refreshes each
        mirror on a store or an uncached reload. Calls invalidate
        mirrors and CFG joins require a valid mirror on every path.

        The rebuilt compiler emitted an exact control object and
        executable. The local witness exercised both branches around
        an optional callback that overwrites caller-saved vector
        registers. Register allocation checking passed. The profiled
        cache prioritizes stack offsets from samples of the exact
        qualified worker. The highest weighted offset was 0x3888.
        The emitted root used three register copies in place of
        three of the 18 static loads from that offset.

        Each worker reproduced all 81 qualified fixture streams and
        all 12 libdeflate Silesia streams. All streams independently
        inflated and kept the destination prefix. The screens used
        all six actor orders in both traversals on dickens, mozilla,
        nci, webster, and x-ray. The prefix-cursor measurements include
        varying M1 load. The profiled screen encountered a storage
        failure before its first timed call. Timing started after
        verifying the archived copies of compiler build files and
        reclaiming their duplicate storage. The raw paired observations
        are retained alongside the aggregated result.

        | Candidate | Candidate | Paired Mech | libdeflate | Candidate / libdeflate | Change vs paired Mech |
        | --- | ---: | ---: | ---: | ---: | ---: |
        """)
    links = dedent("""\

        [Per-file timings and stream checks](observations.json.gz) ·
        [Summary and build identities](summary.json) ·
        [Compiler patch](call-path-spill-cache.patch) ·
        [Sources and instruction samples](source-and-samples.tar.gz)
        """)
    (target / "README.md").write_text(header + "\n".join(table) + "\n" + links)
    print(target)
    print("\n".join(table))


if __name__ == "__main__":
    main()
