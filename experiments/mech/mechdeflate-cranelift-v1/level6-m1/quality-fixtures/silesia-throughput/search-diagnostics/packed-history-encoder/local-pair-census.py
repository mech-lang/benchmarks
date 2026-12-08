"""Measure how often two local predecessor gaps fit in the existing halfword."""

from argparse import ArgumentParser
from collections import Counter
from ctypes import addressof, create_string_buffer
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path


SPAN = 65536
WINDOW = 32768
SHAPES = {
    "seven_bits_each": ((127, 127),),
    "nine_and_five": ((511, 31),),
    "five_and_nine": ((31, 511),),
    "seven_each_or_nine_and_five": ((127, 127), (511, 31)),
    "seven_each_or_five_and_nine": ((127, 127), (31, 511)),
}


def tag(gap, successor, shapes):
    return any(0 < gap <= first and 0 < successor <= second for first, second in shapes)


def count_span(data, gaps, prepared):
    key, queries = prepared["prefix"], prepared["queries"]
    batch, expected, visits, all_paired = queries(data, gaps)
    count = Counter({"queries": len(expected), "visits": visits, "possible_pairs": all_paired})
    for at, initial, budget, mask in zip(batch[0::4], batch[1::4], batch[2::4], batch[3::4], strict=True):
        query = key(data, at)
        path = []
        distance = initial
        while True:
            candidate = at - distance
            gap = gaps[candidate]
            difference = query ^ key(data, candidate)
            path.append(gap)
            if difference & mask == 0 or budget == 1 or distance + gap >= WINDOW:
                break
            distance += gap
            budget -= 1
        count["replayed_visits"] += len(path)
        for name, shapes in SHAPES.items():
            index = 0
            while index + 1 < len(path):
                if tag(path[index], path[index + 1], shapes):
                    count[name] += 1
                    index += 2
                else:
                    index += 1
    assert count["replayed_visits"] == visits
    return count


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("corpus", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    sample = root / "paired-history-refill"
    rows = run_path(str(sample / "prototype.py"))["Rows"]
    prepared = run_path(str(sample / "probe.py"))
    link = run_path(str(root / "linear-history-refill/check-refill.py"))["kernel_function"]
    args.output.mkdir()
    refill, pins = link(args.output, sample / "one-predecessor/native")
    results = {}
    for filename in ("mr", "x-ray", "mozilla", "webster"):
        content = (args.corpus / filename).read_bytes()
        spans, sums = {}, Counter()
        for index in range(6):
            start = (len(content) // SPAN - 2) * index // 5 * SPAN
            data = content[start:start + SPAN + 8]
            source = create_string_buffer(data)
            heads, gaps = rows(False), rows(False)
            refill(addressof(source), heads.address, gaps.address, 0, WINDOW)
            heads.rebase()
            refill(addressof(source), heads.address, gaps.address, WINDOW, WINDOW)
            counts = count_span(data, gaps.long, prepared)
            spans[start] = dict(counts)
            sums.update(counts)
        results[filename] = {"input_sha256": sha256(content).hexdigest(), "spans": spans, "totals": dict(sums)}
    output = {"refill": pins, "gap_limits": SHAPES, "files": results}
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
