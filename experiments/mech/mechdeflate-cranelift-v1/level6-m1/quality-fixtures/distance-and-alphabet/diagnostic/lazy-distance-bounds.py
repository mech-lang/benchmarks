"""Check exact lazy-match choices with a floor from the nearest distance."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy


def plan(history, minimum, mode):
    end = history.end
    tokens = []
    counts = Counter()

    def probe(at, floor, lazy=False):
        available = end - at
        if available < 5:
            return floor, 0
        budget = 17 if lazy else 35
        nice = min(available, 65)
        best, distance = floor, 0
        node = history.links[at]
        while node >= 0 and budget and best < nice:
            tail = max(0, best - 3)
            if available >= 8 and tail and history.links[at + tail] < tail:
                counts["ending_absence"] += 1
                break
            counts["lazy_visits" if lazy else "seek_visits"] += 1
            length = history.width(at, node)
            if length > best:
                best, distance = length, at - node
            node = history.links[node]
            budget -= 1
        return best, distance

    at = 0
    while end - at >= 5:
        length, distance = probe(at, minimum - 1)
        if not distance:
            at += 1
            continue
        while length < min(end - at, 65) and end - at >= 6:
            floor = length if distance <= 4 and length != 4 else length - 1
            after = at + 1
            head = history.links[after]
            if mode != "baseline" and head != -1:
                near = after - head
                if mode == "exact":
                    difference = near.bit_length() + 2 - distance.bit_length()
                    bound = length + (0 if difference < 0 else difference // 4 + 1) - 1
                elif mode == "step" and near >= 4 * distance:
                    bound = length + 1
                else:
                    bound = length if 4 * near >= distance else floor
                bound = max(floor, min(end - after - 1, 64, bound))
                counts["floors_raised"] += bound > floor
                floor = bound
            later, offset = probe(after, floor, True)
            if not offset or 4 * (later - length) + distance.bit_length() <= offset.bit_length() + 2:
                break
            at = after
            length, distance = later, offset
        tokens.append([at, length, distance])
        at += length
    return tokens, dict(counts)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("inventory", type=Path)
    args = cli.parse_args()
    folder = Path(__file__).resolve().parent
    reference = runpy.run_path(str(folder / "medium-reference-cost.py"))
    dictionary = runpy.run_path(str(folder / "shifted-chain-cost.py"))["History"]
    rows = {}
    for fixture in json.loads(args.inventory.read_bytes()):
        if not 2048 < fixture["input_bytes"] < 10000:
            continue
        source = Path(fixture["input"]).read_bytes()
        expected, _ = reference["parse"](source, True)
        history = dictionary(source)
        minimum = reference["initial_floor"](source)
        record = {"input_sha256": sha256(source).hexdigest(), "matches": len(expected), "work": {}}
        for mode in ("baseline", "equal", "step", "exact"):
            tokens, counts = plan(history, minimum, mode)
            assert tokens == expected, (fixture["name"], mode)
            record["work"][mode] = counts
        rows[fixture["name"]] = record
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
