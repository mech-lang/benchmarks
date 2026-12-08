"""Check medium streams that enter adaptive parsing and split blocks."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
from subprocess import run
from tempfile import TemporaryDirectory
import zlib


def fixtures():
    for length in (9999, 10000, 10001, 16383, 16384, 16385, 24576, 32767, 32768):
        for variant in range(4):
            rng = Random((length << 4) + variant)
            first = list(range(32 + variant, 52 + variant))
            second = list(range(160 + variant, 185 + variant))
            boundary = length // 2 + (variant - 1) * min(511, length // 32)
            data = bytearray(rng.choices(first, k=boundary) + rng.choices(second, k=length - boundary))
            if variant % 2:
                # Repeated words can cross the observation boundary. The
                # index and the match history must survive a coding split.
                for at in range(256, length - 72, 317):
                    offset = 37 + at % 171
                    data[at:at + 29] = data[at - offset:at - offset + 29]
            yield f"adaptive-{length}-{variant}", bytes(data), variant


def measure(worker, input_path, prefix_path, prefix, capacity, data, blocks):
    result = run([worker, input_path, prefix_path, str(capacity), "--verify"], capture_output=True)
    if result.returncode:
        return {"returncode": result.returncode, "error": result.stderr.decode(errors="replace").strip()}
    packet = result.stdout
    if not packet.startswith(prefix):
        return {"error": "destination prefix changed"}
    stream = packet[len(prefix):]
    inflater = zlib.decompressobj(-15)
    try:
        decoded = inflater.decompress(stream) + inflater.flush()
    except zlib.error as error:
        return {"error": str(error)}
    if decoded != data or not inflater.eof or inflater.unused_data or inflater.unconsumed_tail:
        return {"error": "raw DEFLATE stream did not decode to the input"}
    spans = [{"begin": block["start"], "end": block["stop"], "type": block["kind"], "bits": block["bits"]}
             for block in blocks(stream, data)]
    return {"sha256": sha256(stream).hexdigest(), "bytes": len(stream), "blocks": spans}


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    args = parser.parse_args()
    actors = {role: getattr(args, role).resolve() for role in ("baseline", "candidate", "reference")}
    blocks = runpy.run_path(str(Path(__file__).parent / "diagnostic/deflate_blocks.py"))["blocks"]
    rows = {}
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        input_path, prefix_path = root / "input", root / "prefix"
        for name, data, variant in fixtures():
            prefix = b"existing destination" if variant % 2 else b""
            input_path.write_bytes(data)
            prefix_path.write_bytes(prefix)
            capacity = len(prefix) + (len(data) if variant in (2, 3) else 0)
            outputs = {role: measure(worker, input_path, prefix_path, prefix, capacity, data, blocks)
                       for role, worker in actors.items()}
            rows[name] = {"input_sha256": sha256(data).hexdigest(), "bytes": len(data),
                          "prefix_bytes": len(prefix), "capacity": capacity, "streams": outputs}
    failures = {role: [name for name, row in rows.items() if "error" in row["streams"][role]] for role in actors}
    splits = [name for name, row in rows.items() if len(row["streams"]["candidate"].get("blocks", ())) > 1]
    comparable = {name: row["streams"] for name, row in rows.items()
                  if "bytes" in row["streams"]["candidate"] and "bytes" in row["streams"]["reference"]}
    changed = [name for name, streams in comparable.items() if streams["reference"] != streams["candidate"]]
    reference_size_failures = [name for name in changed
                               if comparable[name]["candidate"]["bytes"] >= comparable[name]["reference"]["bytes"]]
    larger = [name for name, streams in comparable.items()
              if streams["candidate"]["bytes"] > min(stream["bytes"] for stream in streams.values()
                                                     if "bytes" in stream)]
    report = {"workers": {role: sha256(path.read_bytes()).hexdigest() for role, path in actors.items()},
              "checked": rows, "failures": failures, "splits": splits, "changed_from_reference": changed,
              "reference_size_failures": reference_size_failures,
              "larger_than_a_comparator": larger}
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(f"{len(rows)} inputs, {len(splits)} candidate splits, {len(changed)} changed from libdeflate, "
          f"{len(reference_size_failures)} size failures against libdeflate")
    print("Failures", {role: len(names) for role, names in failures.items()})
    if failures["candidate"] or failures["reference"] or reference_size_failures or not splits:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
