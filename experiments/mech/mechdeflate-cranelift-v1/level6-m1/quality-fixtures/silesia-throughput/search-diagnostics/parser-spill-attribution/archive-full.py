"""Record the direct replay comparison on both complete suites."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from statistics import mean

def read(path):
    return json.loads(path.read_text())

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode")
    mode = parser.parse_args().mode
    stage = Path(__file__).resolve().parent
    lab = stage.parent.parent
    evidence = lab.parent / (
        "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/"
        "quality-fixtures/silesia-throughput/search-diagnostics/parser-spill-attribution"
    )
    artifact = stage / mode
    benchmark = read(stage / "starting-qualification.json")
    support = run_path(str(lab/"quality-round/archive-huffman-and-probe-trials.py"))
    fixtures = support["observations"](stage / f"{mode}-full-fixtures")
    silesia_root = stage / f"{mode}-full-silesia"
    silesia = {name: read(silesia_root / f"{name}.json") for name in ("pins", "verified", "forward", "reverse")}
    checks = next((snapshot for path in stage.glob("verified-*.json")
                   if mode in (snapshot := read(path))["worker_sha256"]), None)
    assert checks is not None
    expected = {
        "candidate": digest(artifact / "worker"), "previous": digest(Path(benchmark["worker"])),
        "libdeflate": digest(lab/"libdeflate")
    }
    assert expected["candidate"] == checks["worker_sha256"][mode]
    assert expected["previous"] == checks["worker_sha256"]["incumbent"]
    assert expected["libdeflate"] == checks["worker_sha256"]["libdeflate"]
    for suite, count, cycles, control in (
        (fixtures, 81, 3, "incumbent"), (silesia, 12, 1, "parity")
    ):
        assert suite["pins"]["cycles"] == cycles and len(suite["verified"]) == count
        assert suite["pins"]["actor_sha256"] == {
            "candidate": expected["candidate"], "libdeflate": expected["libdeflate"], control: expected["previous"],
        }
        for direction in ("forward", "reverse"):
            assert suite[direction].keys() == suite["verified"].keys()
            assert all(len(row["blocks"]) == 6*cycles for row in suite[direction].values())
        for name, row in suite["verified"].items():
            prior = checks["fixtures"][name] if count == 81 else checks["silesia"][name]["streams"]
            assert row["candidate"] == row[control] == prior[mode]
            assert row["libdeflate"] == prior["libdeflate"]
    fixture_score = {name: support["strict_score"](fixtures, name) for name in ("candidate", "incumbent")}
    silesia_score = {name: support["strict_score"](silesia, name) for name in ("candidate", "parity")}
    assert fixture_score["candidate"]["byte_identical"] == 74
    assert fixture_score["candidate"]["smaller"] == 7
    assert silesia_score["candidate"]["byte_identical"] == 12
    assert silesia_score["candidate"]["compressed_bytes"] == 67_509_984
    roles = ("candidate", "parity", "libdeflate")
    sums = {direction: {role: sum(row["median_ns_per_call"][role] for row in silesia[direction].values())/1e9
                        for role in roles} for direction in ("forward", "reverse")}
    pooled = {role: mean(d[role] for d in sums.values()) for role in roles}
    pins = read(artifact / "object-report.json")
    assert digest(artifact / "program.o") == pins["object_sha256"]
    summary = {
        "mode": mode, "worker_sha256": expected, "native_object": pins,
        "fixture_scores": fixture_score, "silesia_scores": silesia_score,
        "silesia_direction_seconds": sums, "silesia_pooled_seconds": pooled,
        "silesia_time_over_libdeflate": pooled["candidate"] / pooled["libdeflate"],
        "prior_qualified_seconds": benchmark["candidate_seconds"], "goal_seconds": benchmark["target_seconds"],
    }
    (evidence / f"full-{mode}.json").write_text(json.dumps(summary, indent=2) + "\n")
    with gzip.open(evidence / f"full-{mode}-observations.json.gz", "wt", compresslevel=1) as file:
        json.dump({"fixtures": fixtures, "silesia": silesia}, file)
    copyfile(stage / "qualify-replay.sh", evidence / "qualify-replay.sh")
    copyfile(stage / "archive-full.py", evidence / "archive-full.py")
    print(json.dumps({
      "fixture_wins": {role: score["strict_timing_wins"] for role, score in fixture_score.items()},
      "fixture_losses": [name for name,row in fixture_score["candidate"]["fixtures"].items()
                         if max(row["time_over_libdeflate"]["forward"], row["time_over_libdeflate"]["reverse"]) >= 1],
      "silesia_pooled_seconds": pooled, "silesia_time_over_libdeflate": summary["silesia_time_over_libdeflate"],
    }, indent=2))


if __name__ == "__main__":
    main()
