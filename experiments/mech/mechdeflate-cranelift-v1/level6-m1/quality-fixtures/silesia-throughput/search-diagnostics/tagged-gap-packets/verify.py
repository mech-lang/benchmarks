"""Verify raw DEFLATE streams and record tagged-packet coverage."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from subprocess import run


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("modes", nargs="+")
    parser.add_argument("--mech", action="store_true")
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    evidence = lab.parent / "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1"
    verify = run_path(str(evidence / "fixture-parity/measure.py"))["verify"]
    prefix = stage / "empty-prefix"
    prefix.write_bytes(b"")
    qualified = json.loads((root / "latest-qualified.json").read_text())
    reference = "incumbent" if args.mech else "four-predecessors"
    baseline = Path(qualified["worker"]) if args.mech else root / "reference-four-exact/worker"
    actors = {
        "libdeflate": lab / "libdeflate",
        reference: baseline,
        **{mode: stage / mode / "worker" for mode in args.modes},
    }
    manifest = (args.corpus / "corpus.json").read_bytes()
    fixture_index = args.fixtures.read_bytes()
    assert sha256(manifest).hexdigest() == "43a4bd756c15eb336f7adba9d0b3a3764efbc8d3cd6ab91d505f3827a03aad67"
    cases = [{
        "name": name, "input": str(args.corpus / name), "prefix": str(prefix),
        "prefix_bytes": 0, "capacity": 0, "input_bytes": row["bytes"], "input_sha256": row["sha256"],
    } for name, row in json.loads(manifest)["files"].items()]
    fixtures = json.loads(fixture_index)
    assert len(fixtures) == 81 and len(cases) == 12

    census_modes = set(actors) & {"census", "dense-census", "snapshot-census", "late-census"}
    assert len(census_modes) <= 1
    census = next(iter(census_modes), None)
    regular = {name: actor for name, actor in actors.items() if name != census}

    def verify_case(case, expected):
        streams = verify(case, regular)
        assert all(stream == streams[expected] for name, stream in streams.items()
                   if name != "libdeflate" or expected == "libdeflate"), case["name"]
        if census is None:
            return streams, {}
        record = run([actors[census], case["input"], case["prefix"], str(case["capacity"]), "--verify"],
                     capture_output=True, check=True)
        prefix_bytes = Path(case["prefix"]).read_bytes()
        assert record.stdout.startswith(prefix_bytes)
        compressed = record.stdout[len(prefix_bytes):]
        streams[census] = {"sha256": sha256(compressed).hexdigest(), "bytes": len(compressed)}
        assert streams[census] == streams["libdeflate"]
        tag = b"tagged-gap-packets " if census == "census" else b"dense-position-rings "
        lines = [line.split() for line in record.stderr.splitlines() if line.startswith(tag)]
        assert len(lines) == 1
        fields = [int(field) for field in lines[0][1:]]
        if census == "census":
            visits, unknown, rejects, groups = fields
            assert 0 <= groups <= rejects <= visits - unknown <= visits
            names = ("visits", "unknown", "rejects", "group_opportunities")
        else:
            updates, admissions, direct, ordinary = fields
            assert 0 <= admissions <= updates and min(direct, ordinary) >= 0
            names = ("ring_updates", "ring_admissions", "ring_visits", "ordinary_visits")
        return streams, dict(zip(names, fields, strict=True))

    checked_corpus = {}
    totals = Counter()
    for case in cases:
        streams, counts = verify_case(case, "libdeflate")
        checked_corpus[case["name"]] = {"streams": streams, "counts": counts}
        totals.update(counts)
        print(case["name"], counts, flush=True)
    expected = "incumbent" if args.mech else "libdeflate"
    checked_fixtures = {case["name"]: verify_case(case, expected)[0] for case in fixtures}
    if args.mech:
        rows = checked_fixtures.values()
        assert sum(row["incumbent"] == row["libdeflate"] for row in rows) == 74
        assert sum(row["incumbent"]["bytes"] < row["libdeflate"]["bytes"] for row in rows) == 7
    result = {
        "corpus_sha256": sha256(manifest).hexdigest(),
        "fixture_index_sha256": sha256(fixture_index).hexdigest(),
        "worker_sha256": {name: sha256(binary.read_bytes()).hexdigest() for name, binary in actors.items()},
        "silesia": checked_corpus,
        "fixtures": checked_fixtures,
        "census_totals": dict(totals),
    }
    (stage / ("verified-" + "-".join(args.modes) + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    print(dict(totals), flush=True)


if __name__ == "__main__":
    main()
