"""Recover main-thread leaf counts from raw macOS sample call graphs."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
import gzip
import json
import re


FRAME = re.compile(r"^([ +!:|]*)(\d+) (.*)$")
IMAGE = re.compile(r"^(.*?)\s+\(in ([^)]+)\)(.*)$")
UNSYMBOLIZED = re.compile(r"\s+load address (0x[0-9a-f]+) \+ (0x[0-9a-f]+)\s+\[(0x[0-9a-f]+)\]")


def worker_symbols(worker):
    load_commands = check_output(["/usr/bin/otool", "-l", worker], text=True)
    base = int(re.search(r"segname __TEXT\s+vmaddr (0x[0-9a-f]+)", load_commands)[1], 16)
    section = re.search(r"sectname __text\s+segname __TEXT\s+addr (0x[0-9a-f]+)\s+size (0x[0-9a-f]+)", load_commands)
    start, size = (int(value, 16) for value in section.groups())
    symbols = {}
    for line in check_output(["/usr/bin/nm", "-nm", worker], text=True).splitlines():
        if "(__TEXT,__text)" in line:
            address, symbol = line.split()[0], line.split()[-1]
            symbols[int(address, 16)] = symbol.removeprefix("_")
    return base, start, start + size, sorted(symbols), symbols


def describe_frame(frame, worker_name, geometry):
    match = IMAGE.match(frame)
    if not match:
        return frame
    symbol, image, suffix = match.groups()
    if symbol != "???":
        return symbol
    if image != worker_name:
        return f"Unresolved in {image}"
    load, offset, pc = (int(value, 16) for value in UNSYMBOLIZED.fullmatch(suffix).groups())
    assert load + offset == pc, frame
    base, start, end, addresses, symbols = geometry
    address = base + offset
    assert start <= address < end, frame
    return symbols[addresses[bisect_right(addresses, address) - 1]]


def leaf_counts(report, worker_name, geometry):
    graph = report.split("\nCall graph:\n", 1)[1].split("\nTotal number in stack", 1)[0]
    stack = []
    counts = Counter()
    total = None

    def collect():
        _, remaining, frame = stack.pop()
        assert remaining >= 0, frame
        if remaining:
            counts[describe_frame(frame, worker_name, geometry)] += remaining

    for row in graph.splitlines():
        if not row.strip():
            continue
        prefix, count, frame = FRAME.fullmatch(row).groups()
        count = int(count)
        depth = len(prefix)
        if total is None:
            if "DispatchQueue_1: com.apple.main-thread" in frame:
                total = count
                stack.append([depth, count, frame])
            continue
        if depth <= stack[0][0]:
            break
        while depth <= stack[-1][0]:
            collect()
        stack[-1][1] -= count
        stack.append([depth, count, frame])
    while stack:
        collect()
    assert total == counts.total(), (total, counts)
    return total, dict(counts.most_common())


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("reports", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("incumbent", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--selected", default="all-ending-absence")
    args = parser.parse_args()
    run = json.loads((args.reports / "summary.json").read_text())
    pins = json.loads((args.archive / "build-pins.json").read_text())
    workers = {"incumbent": args.incumbent, "candidate": args.candidate}
    expected = {"incumbent": pins["baseline"], "candidate": pins["trials"][args.selected]}
    geometries = {}
    for actor, worker in workers.items():
        assert sha256(worker.read_bytes()).hexdigest() == run["actors"][actor] == expected[actor]["worker"]["sha256"]
        geometries[actor] = worker_symbols(worker)

    raw = {}
    observations = {}
    for fixture, actors in run["samples"].items():
        observations[fixture] = {}
        assert actors["incumbent"]["input_sha256"] == actors["candidate"]["input_sha256"]
        assert actors["incumbent"]["output_bytes_with_prefix"] == actors["candidate"]["output_bytes_with_prefix"]
        for actor, statistics in actors.items():
            name = f"{fixture}.{actor}.sample.txt"
            raw[name] = (args.reports / name).read_text()
            total, counts = leaf_counts(raw[name], workers[actor].name, geometries[actor])
            assert total == statistics["main_thread_samples"]
            for symbol, count in statistics["leaves"].items():
                assert counts[symbol] == count, (fixture, actor, symbol, count, counts[symbol])
            observations[fixture][actor] = dict(statistics, leaves=counts)

    summary = {"worker_sha256": run["actors"], "main_thread_leaf_samples": observations}
    (args.archive / "cpu-sample-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    evidence = {"run": run, "summary": summary, "raw_sample_reports": raw}
    (args.archive / "cpu-samples.json.gz").write_bytes(gzip.compress(json.dumps(evidence).encode(), mtime=0))


if __name__ == "__main__":
    main()
