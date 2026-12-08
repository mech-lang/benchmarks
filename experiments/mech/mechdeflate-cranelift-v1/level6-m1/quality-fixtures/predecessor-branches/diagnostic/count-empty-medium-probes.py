"""Count medium-parser probes that can return before loading the input word."""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import runpy


def plan(history, minimum):
    counts = Counter()
    tokens = []

    def probe(position, floor, budget):
        remaining = history.end - position
        if remaining < 5:
            return floor, 0
        lane = "seek" if budget == 35 else "lookahead"
        counts[lane] += 1
        node = history.links[position]
        if node < 0:
            counts[lane + "_empty"] += 1
        nice = min(remaining, 65)
        best, distance = floor, 0
        while node >= 0 and budget and best < nice:
            width = history.width(position, node)
            if width > best:
                best, distance = width, position - node
            node = history.links[node]
            budget -= 1
        return best, distance

    at = 0
    while history.end - at >= 5:
        width, distance = probe(at, minimum - 1, 35)
        if not distance:
            at += 1
            continue
        while width < min(history.end - at, 65):
            floor = width if distance <= 4 and width != 4 else width - 1
            later, offset = probe(at + 1, floor, 17)
            if not offset or later < width or 4 * (later - width) + distance.bit_length() <= offset.bit_length() + 2:
                break
            at += 1
            width, distance = later, offset
        tokens.append([at, width, distance])
        at += width
    return tokens, dict(counts)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("inventory", type=Path)
    args = cli.parse_args()
    here = Path(__file__).resolve().parent
    reference = runpy.run_path(str(here / "medium-reference-cost.py"))
    dictionary = runpy.run_path(str(here / "shifted-chain-cost.py"))["History"]
    rows = {}
    for fixture in json.loads(args.inventory.read_text()):
        if not 2048 < fixture["input_bytes"] < 10000:
            continue
        source = Path(fixture["input"]).read_bytes()
        expected, work = reference["parse"](source, True)
        actual, visits = plan(dictionary(source), reference["initial_floor"](source))
        assert actual == expected, fixture["name"]
        assert visits.get("seek", 0) + visits.get("lookahead", 0) == work["probes"]
        rows[fixture["name"]] = {"matches": len(actual), "probes": work["probes"], **visits}
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
