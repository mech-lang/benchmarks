"""Demonstrate rejection of schema-valid changes on disposable receipt copies."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MARKER = "[Checked admission inventory] "


def alter_reads(root, sites):
    log = root / "checks" / "encoder-after.stderr"
    lines = log.read_text().splitlines(keepends=True)
    for index, line in enumerate(lines):
        if not line.startswith(MARKER):
            continue
        inventory = json.loads(line[len(MARKER):])
        sampler, = [r for r in inventory["nested_byte_tables"]["regions"] if r["iteration"] == 12]
        sampler["proof"]["downstream"]["consuming_read_sites"] = sites
        lines[index] = MARKER + json.dumps(inventory) + "\n"
        break
    else:
        raise RuntimeError("missing admission inventory")
    log.write_text("".join(lines))


def alter_digests(root):
    path = root / "v8-object-files.json"
    values = json.loads(path.read_text())
    for form in ("source", "bytecode"):
        values[f"pinned/{form}/program.o"] = "0" * 64
    path.write_text(json.dumps(values))


def run():
    with tempfile.TemporaryDirectory() as temp:
        for label, alter, expected in (
            ("incorrect read", lambda root: alter_reads(root, [436]), "exactly [435]"),
            ("additional read", lambda root: alter_reads(root, [435, 436]), "exactly [435]"),
            ("equal wrong digests", alter_digests, "v8 digest differs from sealed 9ca2056f"),
        ):
            copy = Path(temp) / "receipt"
            shutil.copytree(ROOT, copy)
            alter(copy)
            result = subprocess.run(
                [sys.executable, str(ROOT / "verify-qualification.py"), "--receipt", str(copy)],
                text=True, capture_output=True, check=False,
            )
            if result.returncode != 1 or expected not in result.stderr:
                raise SystemExit(f"{label}: unexpected outcome {result}")
            print(f"{label}: {result.stderr.strip()}")
            shutil.rmtree(copy)


if __name__ == "__main__":
    run()
