"""Compare checked word reads on row, column, and rectangular native inputs."""

from collections import Counter
from pathlib import Path
from subprocess import run
import json
import os

stage = Path(__file__).resolve().parent
counts = Counter()
request = stage / "witness-bytes"
prefix = stage / "witness-prefix"
records = []
for mode, width in (("dynamic", 4), ("row", 4), ("short-guard", 3)):
    controls = [stage / f"witness-{mode}-{variant}" / "worker" for variant in ("control", "checked")]
    for size in range(13):
        data = bytes((41 * i + 11) % 256 for i in range(size))
        request.write_bytes(data)
        row_counts = [1]
        if mode == "dynamic" and size > 1:
            row_counts += [r for r in (2, 3, 4, size) if r <= size and size % r == 0]
            row_counts = sorted(set(row_counts))
        for rows in row_counts:
            columns = size // rows
            linear = bytes(data[r * columns + c] for c in range(columns) for r in range(rows))
            geometry = "row" if rows == 1 else "column" if columns == 1 else "matrix"
            context = dict(os.environ, MECH_WITNESS_ROWS=str(rows))
            for start in sorted({0, 1, max(0, size - 4), max(0, size - 3), 255}):
                for steps in (0, 1, 3):
                    prefix.write_bytes(bytes((start, steps)))
                    arguments = [request, prefix, "64", "--verify"]
                    before, after = [run([w, *arguments], capture_output=True, env=context) for w in controls]
                    actual = (after.returncode, after.stdout, after.stderr)
                    testcase = (mode, rows, columns, start, steps)
                    assert actual == (before.returncode, before.stdout, before.stderr), testcase
                    readable = [at for at in range(start, start + steps) if at <= size - width]
                    if (steps and size < width) or any(at + 4 > size for at in readable):
                        assert after.returncode and not after.stdout, testcase
                        counts[(mode, geometry, "failure")] += 1
                    else:
                        total = 0
                        for at in readable:
                            total ^= int.from_bytes(linear[at:at+4], "little")
                        assert after.returncode == 0 and after.stdout == bytes((start, steps)) + total.to_bytes(8, "little"), testcase
                        counts[(mode, geometry, "success")] += 1
                    records.append({"source_kind": mode, "rows": rows, "columns": columns,
                                    "start": start, "steps": steps, "status": after.returncode,
                                    "output": after.stdout.hex(), "stderr": after.stderr.decode()})
summary = [{"source_kind": mode, "geometry": shape, "outcome": status, "cases": number}
           for (mode, shape, status), number in sorted(counts.items())]
(stage / "witness-results.json").write_text(json.dumps({"counts": summary, "cases": records}, indent=2) + "\n")
print(f"{len(records)} matched results across row, column, and matrix backing")
