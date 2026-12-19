"""Check campaign exits and transcript hashes against the unmodified release verdict."""
import hashlib
import json


def phase_results(logs, verdict):
    def need(value, name):
        if not value:
            raise ValueError(name)

    names = set("""prepare build compiler-checks functional pilot smoke freeze known-plan
                   public-plan known-before performance tamper verify verify-replay
                   known-collect known-after known-replay public-collect public-verify""".split())
    need({p.name for p in logs.iterdir() if p.is_dir()} == names, "phase inventory")
    result = {}
    for name in sorted(names):
        base = logs / name
        manifest = (base/'control.sha256').read_text().splitlines()
        actual = [hashlib.sha256((base/f).read_bytes()).hexdigest()+'  '+f
                  for f in ("started", "ended", "phase", "stdout", "stderr", "exit")]
        need(manifest == actual, name+" transcript")
        expected = 'verify' if name == 'verify-replay' else name
        need((base/'phase').read_text().strip() == expected, name+" phase")
        result[name] = int((base/'exit').read_text())

    status = verdict["overall"]
    need(status in ("accepted", "rejected"), "verdict")
    passed = status == "accepted"
    states = dict(integrity="passed", compiler="passed", functional="passed",
                  performance="passed" if passed else "failed")
    need(states == verdict["states"], "release states")
    rc = 0 if passed else 2
    expected = dict.fromkeys(names, 0)
    expected.update({"verify":rc, "verify-replay":rc, "tamper":0 if passed else 1})
    need(expected == result, "phase exit mismatch")
    for op in ("verify", "verify-replay"):
        text = (logs/op/'stdout').read_text()
        marker = f"Final verifier exit {rc}\n"
        need(text.count(marker) == 1, op+" decision count")
        observed, _ = json.JSONDecoder().raw_decode(text.split(marker)[1].lstrip())
        need(observed == verdict, op+" verdict")
    text = (logs/"tamper"/"stdout").read_text().splitlines()
    originals = [r for r in text if r.startswith("unmodified ")]
    need(len(originals)==1 and originals[0].startswith(f"unmodified {rc} {status} "), "unaltered control")
    tests = [r.split(" 1 rejected ")[0] for r in text if " 1 rejected " in r]
    need(len(set(tests)) == len(tests) == 41, "mutation count")
    if not passed:
        need("unmodified run did not qualify" in (logs/"tamper"/"stderr").read_text(), "tamper stop reason")
    return result
