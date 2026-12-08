"""Count lookahead heads already ruled out by the previous exact match."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
from subprocess import check_output
import zlib


def medium(history, minimum, skip):
    output = []
    visits = Counter()
    end = history.end

    def probe(at, floor, previous=0):
        node = history.links[at]
        attempts = 17 if previous else 35
        nice = min(end - at, 65)
        if previous:
            visits["lookaheads"] += 1
            if node >= 0 and at - node == previous:
                visits["same_head"] += 1
                visits["no_older_candidate"] += history.links[node] < 0
                if skip:
                    assert history.width(at, node) <= floor
                    node = history.links[node]
                    attempts -= 1
        best, distance = floor, 0
        while node >= 0 and attempts and best < nice:
            tail = max(0, best - 3)
            if end - at >= 8 and tail and history.links[at + tail] < tail:
                break
            visits["compared_heads"] += 1
            width = history.width(at, node)
            if width > best:
                best, distance = width, at - node
            node = history.links[node]
            attempts -= 1
        return best, distance

    at = 0
    while end - at >= 5:
        length, distance = probe(at, minimum - 1)
        if not distance:
            at += 1
            continue
        while length < min(end - at, 65) and end - at >= 6:
            floor = length if distance <= 4 and length != 4 else length - 1
            next_length, next_distance = probe(at + 1, floor, distance)
            if not next_distance or 4 * (next_length - length) + distance.bit_length() <= next_distance.bit_length() + 2:
                break
            length, distance = next_length, next_distance
            at += 1
        output.append([at, length, distance])
        at += length
    return output, dict(visits)


def final_matches(data, tokens, bucket):
    heads = {}
    pending = {position + 1: (position, length, distance) for position, length, distance in tokens
               if length < min(65, len(data) - position) and len(data) - position >= 6}
    visits = Counter(eligible=len(pending))
    for at in range(len(data) - 4):
        slot = bucket(data, at)
        before = heads.get(slot, -1)
        heads[slot] = at
        if at not in pending or before < 0:
            continue
        position, length, distance = pending[at]
        if at - before == distance:
            visits["same_head"] += 1
            assert data[at:at + length - 1] == data[before:before + length - 1]
            assert data[position + length] != data[before + length - 1]
    return dict(visits)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("inventory", type=Path)
    cli.add_argument("worker", type=Path)
    args = cli.parse_args()
    here = Path(__file__).resolve().parent
    chain = runpy.run_path(str(here / "shifted-chain-cost.py"))
    reference = runpy.run_path(str(here / "medium-reference-cost.py"))
    blocks = runpy.run_path(str(here / "deflate_blocks.py"))["blocks"]
    fixtures = ("prefix-natural-4096", "prefix-natural-8192", "prefix-natural-32768", "prefix-natural-1048576")
    rows = {}
    for fixture in json.loads(args.inventory.read_bytes()):
        name = fixture["name"]
        if name not in fixtures:
            continue
        data = Path(fixture["input"]).read_bytes()
        complete = check_output([args.worker.resolve(), fixture["input"], fixture["prefix"], str(fixture["capacity"]), "--verify"])
        prefix = Path(fixture["prefix"]).read_bytes()
        assert complete.startswith(prefix)
        stream = complete[len(prefix):]
        assert zlib.decompress(stream, -15) == data
        tokens = [token for block in blocks(stream, data) for token in block["tokens"]]
        record = {"input_sha256": sha256(data).hexdigest(), "stream_sha256": sha256(stream).hexdigest(),
                  "final_matches": final_matches(data, tokens, chain["bucket"])}
        if len(data) < 10000:
            history = chain["History"](data)
            floor = reference["initial_floor"](data)
            first, status = medium(history, floor, False)
            second, optimized = medium(history, floor, True)
            assert first == second == tokens
            record["exact_model"] = {"baseline": status, "skip": optimized}
        rows[name] = record
    assert set(rows) == set(fixtures)
    print(json.dumps({"worker_sha256": sha256(args.worker.read_bytes()).hexdigest(), "fixtures": rows}, indent=2))


if __name__ == "__main__":
    main()
