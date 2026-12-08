"""Resume the saved traversal after an interrupted timing write."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    pending = path.with_suffix(".json.partial")
    pending.write_text(json.dumps(value, indent=2) + "\n")
    pending.replace(path)


def main():
    cli = ArgumentParser(description=__doc__)
    for name in ("harness", "corpus", "parity", "candidate", "libdeflate", "output"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    helpers = run_path(str(args.harness))
    path = args.output
    pins = load(path / "pins.json")
    actors = {name: getattr(args, name).resolve() for name in ("libdeflate", "parity", "candidate")}
    assert pins["actor_sha256"] == {role: sha256(binary.read_bytes()).hexdigest() for role, binary in actors.items()}
    raw = (args.corpus / "corpus.json").read_bytes()
    assert sha256(raw).hexdigest() == pins["corpus_sha256"]
    manifest = json.loads(raw)["files"]
    verified = load(path / "verified.json")
    assert set(manifest) == set(verified)
    prefix = path / "empty-prefix"
    assert prefix.read_bytes() == b""
    names = list(manifest)
    assert list(load(path / "forward.json")) == names
    target = path / "reverse.json"
    rows = load(target)
    order = list(reversed(names))
    assert list(rows) == order[:len(rows)]
    missing = order[len(rows):]
    assert missing == ["mozilla", "dickens"]
    assert not (path / "resume.json").exists()
    original_hash = sha256(target.read_bytes()).hexdigest()
    for index, name in enumerate(order):
        if name in rows:
            continue
        info = manifest[name]
        case = {
            "name": name, "input": str(args.corpus / name), "prefix": str(prefix), "prefix_bytes": 0, "capacity": 0,
            "input_bytes": info["bytes"], "input_sha256": info["sha256"],
        }
        assert helpers["verify"](case, actors) == verified[name]
        row = helpers["measure"](index, case, actors, verified[name], "reverse", pins["cycles"])
        rows[name] = row
        save(target, rows)
        print("saved", name, row["median_ns_per_call"], flush=True)
    save(path / "resume.json", {"prior_reverse_sha256": original_hash,
                               "prior_reverse_rows": len(order) - len(missing), "measured": missing,
                               "reason": "The original process exited on a disk-space error saving a timing row."})


if __name__ == "__main__":
    main()
