from contextlib import ExitStack
from hashlib import file_digest, sha256
import json
from pathlib import Path
import subprocess
import sys
import zlib


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


refs, before, after, output = map(Path, sys.argv[1:])
corpus = refs / "silesia"
source = corpus / "x-ray"
source_bytes = source.read_bytes()
pins = json.loads((corpus / "corpus.json").read_bytes())["files"]
assert sha256(source_bytes).hexdigest() == pins["x-ray"]["sha256"]
prefix = refs / "level6/silesia/empty-prefix"
assert prefix.stat().st_size == 0
reference = json.loads((refs / "level12-reference.json").read_bytes())
frozen = reference["silesia_independent_inflation"]["x-ray"]
drivers = {"before": before, "after": after}
schedule = (
    (True, ("before", "after"), 0),
    (False, ("after", "before"), 0),
    (False, ("before", "after"), 1),
)
rows = []
with ExitStack() as resources:
    children = {
        role: resources.enter_context(
            subprocess.Popen([path, "12"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        )
        for role, path in drivers.items()
    }
    for warmup, order, slot in schedule:
        for role in order:
            child = children[role]
            child.stdin.write(f"{source} {prefix} 0 {slot}\n".encode())
            child.stdin.flush()
            mech, c, mech_bytes, c_bytes, mech_cpu, c_cpu = map(
                int, child.stdout.readline().split()
            )
            row = {
                "warmup": warmup,
                "archive_order": order,
                "archive": role,
                "first": ("mech", "libdeflate")[slot],
            }
            for actor, expected, ns, size, cpu in (
                ("mech", frozen["F"], mech, mech_bytes, mech_cpu),
                ("libdeflate", frozen["libdeflate"], c, c_bytes, c_cpu),
            ):
                raw = child.stdout.read(size)
                stream = {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}
                assert stream == expected, (role, actor, stream)
                decoder = zlib.decompressobj(-15)
                assert decoder.decompress(raw) + decoder.flush() == source_bytes
                assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
                row[actor] = {"ns": ns, "thread_cpu_ns": cpu, **stream}
            rows.append(row)
    for child in children.values():
        child.stdin.close()
        assert child.wait() == 0
result = {"drivers": {role: digest(path) for role, path in drivers.items()}, "rows": rows}
with output.open("x") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n")
for row in rows:
    if not row["warmup"]:
        m = row["mech"]["ns"] / 1e6
        c = row["libdeflate"]["ns"] / 1e6
        print(f'{row["archive"]}, {row["first"]} first, Mech {m:.3f} ms, libdeflate {c:.3f} ms')
