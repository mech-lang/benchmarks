"""Reconstruct the width trial and short input comparisons from the saved transcripts."""
import csv
from pathlib import Path
import tempfile

from compare17 import compare
import paired_rounds
from short24 import deltas, probe
import verify24 as verify

HERE = Path(__file__).resolve().parent
PANEL = HERE / "short24"
ORIGINAL = "check24g"
TRIAL = "check26"
LABELS = "check23d check24f check24g check24h check24i check24j check26".split()


def main():
    reference = verify.build(ORIGINAL)
    target = verify.build(TRIAL)
    # Same checked objects, peer, worker sources, compiler, wrapper and header.
    verify.same(target[0], reference[0])
    verify.same(target[2:], reference[2:])
    verify.same((HERE / ORIGINAL / "checks/dependencies.sha256").read_bytes(),
                (HERE / TRIAL / "checks/dependencies.sha256").read_bytes())
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        verify.replay(TRIAL, temp)
        compare(temp / "results26", LABELS)
        paired_rounds.main(temp / "rounds26", LABELS)
        for path in ("results26/all.csv", "results26/totals.csv", "rounds26/paired.csv",
                     "rounds26/counts.csv", "rounds26/disagreements.csv"):
            verify.same(verify.digest(temp / path), verify.digest(HERE / path))
        with (temp / "rounds26/paired.csv").open() as f:
            print(TRIAL, verify.scores(TRIAL, list(csv.DictReader(f))))
        probe.BUILDS = (TRIAL,)
        panel = temp / "panel"
        probe.replay(PANEL / "raw26", panel)
        deltas.compare(PANEL / "results", ORIGINAL, panel, TRIAL, panel / "from24g.csv")
        for name in ("ledger.csv", "totals.csv", "from24g.csv"):
            verify.same(verify.digest(panel / name), verify.digest(PANEL / "results26" / name))
        with (panel / "ledger.csv").open() as f:
            rows = list(csv.DictReader(f))
        verify.same(len(rows), 544)
        for policy in ("reuse", "fresh"):
            policy_rows = [r for r in rows if r["policy"] == policy]
            verify.same(len(policy_rows), 272)
            print(policy, sum(r["pass"] == r["paired_pass"] == "True" for r in policy_rows))
    print("Line changes in codegen, runtime, wrapper, Mech source and tests",
          verify.patch_lines(TRIAL))


if __name__ == "__main__":
    main()
