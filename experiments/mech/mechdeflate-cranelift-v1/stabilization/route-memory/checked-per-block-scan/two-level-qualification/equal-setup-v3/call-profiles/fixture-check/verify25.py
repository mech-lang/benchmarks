"""Check every frozen build and replay the development fixture ledger and comparisons."""
from pathlib import Path
import csv
import json
import tempfile

import verify24 as verify
from compare17 import compare
import paired_rounds

HERE = Path(__file__).resolve().parent
TRIALS = dict(ranges=None, unlaid="program.o", exit="program.o", lookup="entry_6.o")


def main():
    base = json.loads((HERE / "check17/manifest.json").read_text())
    labels = ["check25-" + name for name in TRIALS]
    common = None
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        for name, label in zip(TRIALS, labels):
            fixed, *runtime = verify.build(label)
            obj = TRIALS[name]
            folder = HERE / label
            manifest = json.loads((folder / "manifest.json").read_text())
            inputs = manifest["inputs"]
            verify.same(inputs.keys(), base["inputs"].keys())
            changed = {k for k in inputs if inputs[k] != base["inputs"][k]}
            verify.same(changed, {obj} if obj else set())
            verify.same(manifest["files_sha256"]["include/mechdeflate.h"],
                        base["files_sha256"]["include/mechdeflate.h"])
            for k in ("entry_6.o", "program.o"):
                fixed.pop(k)
            if common is None:
                common = (fixed, runtime)
            verify.same((fixed, runtime), common)
            verify.replay(label, temp)
        compare(temp / "results25", labels)
        paired_rounds.main(temp / "rounds25", labels)
        for path in ("results25/all.csv", "results25/totals.csv", "rounds25/paired.csv",
                     "rounds25/counts.csv", "rounds25/disagreements.csv"):
            verify.same(verify.digest(temp / path), verify.digest(HERE / path))
        rows = list(csv.DictReader((temp / "rounds25/paired.csv").open()))
        for label in labels:
            print(label, verify.scores(label, rows))


if __name__ == "__main__":
    main()
