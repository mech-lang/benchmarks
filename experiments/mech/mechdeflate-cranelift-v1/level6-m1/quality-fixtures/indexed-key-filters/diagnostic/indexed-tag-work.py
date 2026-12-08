"""Replay the indexed Level 6 search and count the prefix reads tags replace."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
from subprocess import check_output
import zlib


WINDOW = 32768
MULTIPLIER = 506832829


def bucket(word):
    return ((word * MULTIPLIER) >> 16) & 65535


class Predecessors:
    def __init__(self, data, ranked=False):
        count = len(data)
        self.words = [int.from_bytes(data[at:at + 4], "little") for at in range(count - 3)]
        self.links = [-1] * len(self.words)
        self.same = [False] * len(self.words)
        self.group = [0] * len(self.words)
        self.jumps = [0] * len(self.words)
        self.exact_jumps = [0] * len(self.words)
        self.six_jumps = [0] * len(self.words)
        self.compact_six_jumps = [0] * len(self.words)
        self.fake_seed = bucket(self.words[0]) != 0
        heads = [-1] * 65536
        heads[0] = 0
        if ranked:
            ranks = [0] * len(self.words)
            groups = [-1] * (4 * 65536)
            exact_groups = {data[4]: 0} if not self.fake_seed else {}
            six_heads = [-1] * 65536
            six_tags = [0] * 65536
            self.group[0] = data[4] & 3
            if not self.fake_seed:
                groups[self.group[0]] = 0
                mixed = (int.from_bytes(data[4:6], "little") * MULTIPLIER) & 4294967295
                six_heads[mixed >> 16] = 0
                six_tags[mixed >> 16] = mixed & 65535
        for at in range(1, len(self.words)):
            word = self.words[at]
            key = bucket(word)
            previous = heads[key]
            heads[key] = at
            if ranked:
                fifth = data[at + 4] if at + 4 < count else 0
                tag = fifth & 3
                self.group[at] = tag
                rank = ranks[previous] + 1 if previous >= 0 else 0
                ranks[at] = rank
                slot = 4 * key + tag
                grouped = groups[slot]
                groups[slot] = at
                if grouped >= 0 and at - grouped <= 8191 and rank - ranks[grouped] <= 4:
                    self.jumps[at] = rank - ranks[grouped]
                exact = (key << 8) | fifth
                grouped = exact_groups.get(exact, -1)
                exact_groups[exact] = at
                self.exact_jumps[at] = rank - ranks[grouped] if grouped >= 0 else 36
                pair = int.from_bytes(data[at + 4:at + 6], "little")
                mixed = (((key << 16) | pair) * MULTIPLIER) & 4294967295
                slot, fingerprint = mixed >> 16, mixed & 65535
                older = six_heads[slot]
                if older < 0:
                    self.six_jumps[at] = self.compact_six_jumps[at] = 36
                elif six_tags[slot] == fingerprint:
                    delta = rank - ranks[older]
                    if at - older >= WINDOW or delta >= 36:
                        self.six_jumps[at] = self.compact_six_jumps[at] = 36
                    else:
                        self.six_jumps[at] = delta
                        if at - older <= 4095:
                            self.compact_six_jumps[at] = delta
                six_heads[slot] = at
                six_tags[slot] = fingerprint
            if previous < 0 or at - previous >= WINDOW:
                continue
            self.links[at] = previous
            equal = word == self.words[previous]
            packed_equal = (word & 65535) == (self.words[previous] & 65535)
            if previous != 0 or not self.fake_seed:
                # The upper half of the product and the low half of the key
                # determine the remaining key bits because the multiplier is odd.
                assert equal == packed_equal
            self.same[at] = equal


def minimum(used):
    for ceiling, length in ((5, 9), (7, 8), (9, 7), (15, 6), (44, 5)):
        if used <= ceiling:
            return length
    return 4


def replay(data, blocks, ranked):
    history = Predecessors(data, ranked)
    links, words, same = history.links, history.words, history.same
    n = len(data)
    work = Counter()

    def probe(position, best, depth):
        maximum = min(n - position, 258)
        nice = min(maximum, 65)
        work["probes"] += 1
        if maximum < 5:
            return best, 0
        node = links[position]
        if node < 0:
            return best, 0
        work["query_prefix_reads"] += 1
        distance = 0
        key = words[position]
        equal = same[position]
        group_skip = max(0, history.jumps[position] - 1) if ranked and best >= 4 else 0
        exact_skip = history.exact_jumps[position] - 1 if ranked and best >= 4 else 0
        six_skip = history.six_jumps[position] - 1 if ranked and best >= 5 else 0
        compact_six_skip = history.compact_six_jumps[position] - 1 if ranked and best >= 5 else 0
        for attempt in range(depth):
            if node < 0 or position - node >= WINDOW or best >= nice:
                break
            end = max(0, best - 3)
            if end and links[position + end] < 0:
                work["ending_absences"] += 1
                break
            work["candidate_visits"] += 1
            fifth_equal = False
            if ranked and end:
                group_equal = history.group[node] == history.group[position]
                fifth_equal = data[node + 4] == data[position + 4]
                if attempt < group_skip:
                    assert not group_equal or (node == 0 and history.fake_seed)
                    work["grouped_candidates_skipped"] += 1
                if attempt < exact_skip:
                    assert not fifth_equal or (node == 0 and history.fake_seed)
                    work["exact_candidates_skipped"] += 1
                if attempt < six_skip:
                    assert data[node + 4:node + 6] != data[position + 4:position + 6] or (node == 0 and history.fake_seed)
                    work["six_candidates_skipped"] += 1
                if attempt < compact_six_skip:
                    assert data[node + 4:node + 6] != data[position + 4:position + 6] or (node == 0 and history.fake_seed)
                    work["compact_six_candidates_skipped"] += 1
            actual = words[node] == key
            if equal is None:
                work["edge_tag_prefix_reads"] += 1
                equal = actual
            assert equal == actual
            if end:
                work["baseline_ending_reads"] += 1
                if actual:
                    work["tagged_ending_reads"] += 1
                    if end == 1:
                        work["tagged_fifth_byte_reads"] += 1
                for width in (2, 4):
                    keep = min(width, end)
                    viable = data[node + 4:node + 4 + keep] == data[position + 4:position + 4 + keep]
                    work[f"suffix_{width}_passes"] += viable
                    work[f"suffix_{width}_ending_reads"] += viable and end > width
                ending = words[node + end] == words[position + end]
                same_word = ending and actual
                work["baseline_prefix_reads"] += ending
            else:
                same_word = actual
                work["baseline_prefix_reads"] += 1
            if node == 0 and history.fake_seed:
                assert not same_word
                work["fake_seed_visits"] += 1
            if same_word:
                length = 4
                while length < maximum and data[position + length] == data[node + length]:
                    length += 1
                if length > best:
                    best, distance = length, position - node
            if ranked and best >= 4 and n - position >= 5:
                if attempt >= group_skip and history.group[node] == history.group[position]:
                    group_skip = attempt + history.jumps[node]
                if (attempt >= exact_skip and (fifth_equal or data[node + 4] == data[position + 4])):
                    exact_skip = attempt + history.exact_jumps[node]
            if ranked and best >= 5 and data[node + 4:node + 6] == data[position + 4:position + 6]:
                if attempt >= six_skip:
                    six_skip = attempt + history.six_jumps[node]
                if attempt >= compact_six_skip:
                    compact_six_skip = attempt + history.compact_six_jumps[node]
            equal = equal if same[node] else (False if equal else None)
            node = links[node]
        return best, distance

    for block in blocks:
        begin, expected_stop = block["start"], block["stop"]
        assert block["kind"] in (1, 2)
        hard_stop = n if n - begin < 305000 else begin + 300000
        count = hard_stop - begin
        floor = 4 if count < 512 else minimum(len(set(data[begin:begin + min(count, 4096)])))
        recalc = begin + min(n - begin, 10000)
        frequencies = Counter()
        at, observed, sampled = begin, 0, 0
        actual = []
        while at < expected_stop:
            if at >= recalc:
                cutoff = sum(frequencies.values()) >> 10
                floor = minimum(sum(count > cutoff for count in frequencies.values()))
                recalc += min(n - recalc, at - begin)
            possible_sample = max(begin + 5000, at + max(0, 512 - (observed - sampled)))
            stop = min(hard_stop, recalc)
            if at < possible_sample <= n - 5000:
                stop = min(stop, possible_sample)
            assert at < stop
            start = at
            distance = 0
            while at < stop:
                length, distance = probe(at, floor - 1, 35)
                if distance:
                    break
                at += 1
            frequencies.update(data[start:at])
            observed += at - start
            if distance:
                while length < min(65, n - at) and n - at >= 6:
                    lazy_floor = length if distance <= 4 and length != 4 else length - 1
                    following, offset = probe(at + 1, lazy_floor, 17)
                    if not offset or 4 * (following - length) + distance.bit_length() <= offset.bit_length() + 2:
                        break
                    frequencies[data[at]] += 1
                    observed += 1
                    at += 1
                    length, distance = following, offset
                actual.append([at, length, distance])
                observed += 1
                at += length
            if at < hard_stop and observed - sampled >= 512 and at - begin >= 5000 and n - at >= 5000:
                sampled = observed
        assert at == expected_stop
        assert actual == block["tokens"], (begin, len(actual), len(block["tokens"]))
        work["matched_tokens"] += len(actual)
    return dict(work)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("worker", type=Path)
    parser.add_argument("names", nargs="+")
    parser.add_argument("--ranked-model", action="store_true")
    args = parser.parse_args()
    read_blocks = runpy.run_path(str(Path(__file__).with_name("deflate_blocks.py")))["blocks"]
    inventory = {row["name"]: row for row in json.loads(args.inventory.read_text())}
    rows = {}
    for name in args.names:
        row = inventory[name]
        data = Path(row["input"]).read_bytes()
        assert sha256(data).hexdigest() == row["input_sha256"]
        complete = check_output([args.worker.resolve(), row["input"], row["prefix"], str(row["capacity"]), "--verify"])
        prefix = Path(row["prefix"]).read_bytes()
        assert complete.startswith(prefix)
        stream = complete[len(prefix):]
        assert zlib.decompress(stream, -15) == data
        rows[name] = {"stream_sha256": sha256(stream).hexdigest(), "input_sha256": row["input_sha256"],
                      "work": replay(data, read_blocks(stream, data), args.ranked_model)}
    print(json.dumps({"worker_sha256": sha256(args.worker.read_bytes()).hexdigest(), "fixtures": rows}, indent=2))


if __name__ == "__main__":
    main()
