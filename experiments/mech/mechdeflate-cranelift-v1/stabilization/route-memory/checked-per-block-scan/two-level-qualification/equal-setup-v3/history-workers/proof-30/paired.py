"""Verify both full build identities and audit the original score against paired rounds."""
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "call-profiles/fixture-check"))
import paired_rounds as pr


def check(prefix):
    def read(file):
        return json.loads(file.read_bytes())

    pin = read(ROOT / f"native{prefix}30.json")
    identity = HERE / f"{prefix}30-identity.json"
    archive = read(HERE / f"{prefix}30-manifest.json")
    prior = read(HERE.parent / "proof-28" / f"{prefix}28-manifest.json")
    original = read(ROOT / f"native{prefix}28.json")
    changed = {k for k in prior["inputs"] if prior["inputs"][k] != archive["inputs"][k]}
    pr.q.require(changed == {"libhost.a", "libmech_gpu.rlib"}, "link inputs")
    pr.q.require(prior["files_sha256"]["include/mechdeflate.h"] ==
                 archive["files_sha256"]["include/mechdeflate.h"], "header")
    pr.q.require(hashlib.sha256(identity.read_bytes()).hexdigest() == pin["identity"], "identity")
    pr.q.require(read(identity)["archive"] == pin["archive"] == archive["archive_sha256"], "archive")
    pr.q.require(read(identity)["worker"] == pin["worker"], "worker")
    pr.q.require(pin["compiler"] == archive["compiler_sha256"], "compiler")
    for k in ("shared", "cc", "compiler", "machine", "os", "rust", "sources"):
        pr.q.require(pin[k] == original[k], k)


def main(dest):
    scores = []
    counts = []
    for prefix in ("", "default"):
        check(prefix)
        for number in ("28", "30"):
            name = prefix + number
            rows = [dict(build=name, **r)
                    for r in pr.audit(ROOT / "results" / ("m1-native" + name), True)]
            pr.q.require(len(rows) == 376, name)
            scores.extend(rows)
            for group, n in pr.q.GROUPS.items():
                for level in (6, 12):
                    for policy in pr.q.POLICIES:
                        data = [r for r in rows if (r["group"], r["level"], r["policy"]) ==
                                (group, level, policy)]
                        pr.q.require(len(data) == n, group)
                        counts.append(dict(build=name, level=level, group=group, policy=policy,
                                           cases=n, v3=sum(r["pass"] for r in data),
                                           paired=sum(r["paired_pass"] for r in data),
                                           both=sum(r["pass"] and r["paired_pass"] for r in data)))
    pr.write(dest / "paired.csv", scores)
    pr.write(dest / "counts.csv", counts)
    pr.write(dest / "disagreements.csv",
             [r for r in scores if r["pass"] != r["paired_pass"]], fields=list(scores[0]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
