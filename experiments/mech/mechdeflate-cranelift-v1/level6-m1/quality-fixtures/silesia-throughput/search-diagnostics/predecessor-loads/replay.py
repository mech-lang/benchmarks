"""Verify and replay the recorded ARM64 search transformation."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from struct import pack_into, unpack_from
from subprocess import STDOUT, run


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("receipt", type=Path)
    cli.add_argument("output", type=Path)
    for name in ("parent", "host", "runtime", "allocator"):
        cli.add_argument(f"--{name}", type=Path, required=True)
    args = cli.parse_args()
    receipt = json.loads(args.receipt.read_text())
    pins = receipt["replay_inputs"]
    for name, digest in pins.items():
        assert sha256(getattr(args, name).read_bytes()).hexdigest() == digest, name
    updated = bytearray(args.parent.read_bytes())
    for row in receipt["transform"]["word_changes"]:
        at = receipt["parser_file_offset"] + row["offset"]
        assert unpack_from("<I", updated, at)[0] == row["old"]
        pack_into("<I", updated, at, row["new"])
    out = args.output
    out.mkdir()
    obj, worker = out / "program.o", out / "worker"
    obj.write_bytes(updated)
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             args.host, args.runtime, obj, args.allocator, "-o", worker],
            check=True, stdout=log, stderr=STDOUT)
    result = {name: sha256(path.read_bytes()).hexdigest() for name, path in (("object", obj), ("worker", worker))}
    assert result == receipt["replay_outputs"]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
