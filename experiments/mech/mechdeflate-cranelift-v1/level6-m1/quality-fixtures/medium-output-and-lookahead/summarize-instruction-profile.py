"""Attribute samples from a symbol-stripped profiling copy to its native code."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
from subprocess import check_output


FRAME = re.compile(r"^([ +!:|]*)(\d+) (.*)$")
ADDRESS = re.compile(r"^\?\?\?\s+\(in ([^)]+)\)\s+load address (0x[0-9a-f]+) \+ (0x[0-9a-f]+)\s+\[(0x[0-9a-f]+)\]")
ASM = re.compile(r"^([0-9a-f]{16})\s+(\S.*)$")


def native_text(binary):
    return check_output(["/usr/bin/otool", "-t", binary]).split(b"\n", 1)[1]


def instruction_counts(report, worker_name):
    graph = report.split("\nCall graph:\n", 1)[1].split("\nTotal number in stack", 1)[0]
    stack = []
    counts = Counter()
    images = Counter()
    total = None

    def collect():
        _, leaves, frame = stack.pop()
        assert leaves >= 0
        if not leaves:
            return
        address = ADDRESS.match(frame)
        if address and address[1] == worker_name:
            base, offset, pc = (int(value, 16) for value in address.groups()[1:])
            assert base + offset == pc
            counts[offset] += leaves
        else:
            images[frame.split("  (in ")[-1].split(")", 1)[0]] += leaves

    for line in graph.splitlines():
        if not line.strip():
            continue
        indent, hits, frame = FRAME.fullmatch(line).groups()
        hits = int(hits)
        if total is None:
            if "DispatchQueue_1: com.apple.main-thread" in frame:
                total = hits
                stack.append([len(indent), hits, frame])
            continue
        if len(indent) <= stack[0][0]:
            break
        while len(indent) <= stack[-1][0]:
            collect()
        stack[-1][1] -= hits
        stack.append([len(indent), hits, frame])
    while stack:
        collect()
    assert total == counts.total() + images.total()
    return total, counts, images


def first_instruction_groups(counts, code, first, last, base):
    buckets = Counter()
    for offset, hits in counts.items():
        if first <= base + offset < last:
            buckets[(base + offset - first) // 128 * 128] += hits
    rows = []
    for block, hits in buckets.most_common(12):
        instructions = []
        for address in range(first + block, min(last, first + block + 128), 4):
            if address in code:
                instructions.append({"entry_offset": address - first, "instruction": code[address],
                                     "samples": counts[address - base]})
        rows.append({"entry_offset": block, "samples": hits, "instructions": instructions})
    return rows


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("original", type=Path)
    cli.add_argument("profiles", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    worker = args.profiles / "worker"
    pins = json.loads((args.profiles / "pins.json").read_text())
    assert pins["original_sha256"] == sha256(args.original.read_bytes()).hexdigest()
    assert pins["profile_sha256"] == sha256(worker.read_bytes()).hexdigest()
    text = native_text(args.original)
    assert text == native_text(worker) and pins["text_sha256"] == sha256(text).hexdigest()
    helpers = runpy.run_path(str(Path(__file__).with_name("profile-current-match-loop.py")))
    first, last, base = helpers["symbol_range"](args.original, "mech_compact_closed_v2")
    output = check_output(["/usr/bin/otool", "-tv", args.original], text=True)
    code = {int(match[1], 16): match[2] for line in output.splitlines() if (match := ASM.fullmatch(line))}
    fixtures = {}
    for name in pins["observations"]:
        report = (args.profiles / f"{name}.sample.txt").read_text()
        total, offsets, images = instruction_counts(report, worker.name)
        grouped = first_instruction_groups(offsets, code, first, last, base)
        entry = sum(hits for offset, hits in offsets.items() if first <= base + offset < last)
        fixtures[name] = {"main_thread_samples": total, "entry_samples": entry, "groups": grouped,
                          "other_images": dict(images.most_common()), "all_image_offsets": dict(offsets.most_common())}
        print(name, total, "samples,", entry, "in the entry function")
        for group in grouped[:4]:
            hottest = sorted(group["instructions"], key=lambda instruction: instruction["samples"], reverse=True)[:3]
            print(group["entry_offset"], group["samples"], hottest)
    args.destination.write_text(json.dumps({"pins": pins, "fixtures": fixtures}, indent=2) + "\n")


if __name__ == "__main__":
    main()
