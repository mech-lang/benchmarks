"""Save the complete fixture and Silesia result for the profiled register cache."""

import gzip
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from textwrap import dedent


stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
bench = lab.parent / "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1"
target = bench / "quality-fixtures/silesia-throughput/search-diagnostics/bounded-address-cursor"
tools = run_path(str(lab / "quality-round/archive-huffman-and-probe-trials.py"))
fixtures = tools["observations"](stage / "profiled-full-fixtures")
silesia = tools["observations"](stage / "profiled-full-silesia")
fixture_scores = {name: tools["strict_score"](fixtures, name) for name in ("incumbent", "candidate")}
silesia_score = tools["strict_score"](silesia, "candidate")
assert fixtures["pins"]["actor_sha256"]["incumbent"] == sha256((stage / "profiled-control/worker").read_bytes()).hexdigest()
assert all(streams["incumbent"] == streams["candidate"] for streams in fixtures["verified"].values())
assert all(row["smaller"] == 7 and row["byte_identical"] == 74 for row in fixture_scores.values())
assert silesia_score["byte_identical"] == 12 and silesia_score["compressed_bytes"] == 67509984
for run, count, blocks in ((fixtures, 81, 18), (silesia, 12, 6)):
    assert run["pins"]["cycles"] == 3 and len(run["verified"]) == count
    assert run["pins"]["actor_sha256"]["candidate"] == sha256((stage / "profiled-mirrors/worker").read_bytes()).hexdigest()
    for direction in ("forward", "reverse"):
        assert run[direction].keys() == run["verified"].keys()
        assert all(len(row["blocks"]) == blocks for row in run[direction].values())

times = silesia["summary"]["sum_mean_of_direction_medians_seconds"]
ratio = times["candidate"] / times["libdeflate"]
control = json.loads((root / "latest-qualified.json").read_text())
candidate = fixture_scores["candidate"]["strict_timing_wins"]
incumbent = fixture_scores["incumbent"]["strict_timing_wins"]
losses = {
    actor: [name for name, row in metrics["fixtures"].items()
            if row["time_over_libdeflate"]["forward"] >= 1]
    for actor, metrics in fixture_scores.items()
}
assert set(losses["candidate"]) == set(losses["incumbent"])
summary = {
    "fixture_scores": fixture_scores,
    "silesia_score": silesia_score,
    "same_run_silesia_totals_seconds": times,
    "candidate_silesia_over_libdeflate": ratio,
    "shared_forward_fixture_losses": losses["candidate"],
    "qualified_silesia_seconds": control["candidate_seconds"],
    "target_seconds": control["target_seconds"],
}
raw = {"fixtures": fixtures, "silesia": silesia, "summary": summary}
data = (json.dumps(raw, indent=2, sort_keys=True) + "\n").encode()
results = target / "full-profiled-comparison.json.gz"
results.write_bytes(gzip.compress(data, mtime=0))
assert gzip.decompress(results.read_bytes()) == data
copy2(__file__, target / "archive-full.py")
shared = ", ".join(f"`{name}`" for name in losses["candidate"])
report = dedent(f"""\

    ## Full profiled register-cache comparison

    The candidate won {candidate["forward"]}/81 fixtures forward
    and {candidate["reverse"]}/81 in reverse. The paired incumbent
    won {incumbent["forward"]}/81 forward and
    {incumbent["reverse"]}/81 in reverse. Both missed the same
    forward fixtures, {shared}.
    All 81 candidate streams preserved the incumbent streams,
    including the seven smaller than libdeflate.

    Across Silesia the candidate took {times["candidate"]:.6f} s
    and libdeflate took {times["libdeflate"]:.6f} s ({ratio:.4f}×).
    The 12 compressed streams matched exactly and totaled
    67,509,984 bytes for each worker. The qualified
    2.819188 s worker has its separate 81/81 and Silesia runs.

    [Full timings and stream checks](full-profiled-comparison.json.gz) ·
    [Qualified worker and prior full runs](../neighbor-suffix-reuse/README.md)
    """)
readme = target / "README.md"
existing = readme.read_text()
assert "## Full profiled register-cache comparison" not in existing
readme.write_text(existing + report)
print(f"Full result {candidate} with {times['candidate']:.6f} s vs {times['libdeflate']:.6f} s ({ratio:.4f}×)")
