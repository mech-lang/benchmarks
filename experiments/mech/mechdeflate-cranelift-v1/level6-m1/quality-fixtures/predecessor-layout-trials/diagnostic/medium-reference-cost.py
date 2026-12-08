"""Replay the medium parser's exact decisions and count removed work."""

from collections import Counter
from pathlib import Path
import json
import re
import runpy
from subprocess import check_output
import zlib
from random import Random


def initial_floor(data):
    used = len(set(data[:4096]))
    return (9 if used < 6 else 8 if used < 8 else 7 if used < 10 else
            6 if used < 16 else 5 if used < 45 else 4)


def parse(data, packed, early_limit=None, depth=35, lazy_depth=17, bucket_profile=None):
    end = len(data)
    assert 2048 < end < 10000
    heads = {}
    next_link = {}
    counters = Counter()
    occupation = Counter()
    tokens = []
    minimum = initial_floor(data)

    def bucket(position):
        if position == 0:
            return 0
        word = int.from_bytes(data[position:position+4], "little")
        return (word*506832829 & 0xffffffff) >> 16

    def record_insertion(slot):
        before = occupation[slot]
        occupation[slot] += 1
        bucket_profile['insertions'][before] += 1
        return before

    def probe(position, floor, attempts):
        if end-position < 5:
            return floor, 0
        maximum = min(end-position, 258)
        nice = min(maximum, 65)
        slot = bucket(position)
        counters["probes"] += 1
        if bucket_profile is not None:
            predecessors = record_insertion(slot)
            bucket_profile['probes'][predecessors] += 1
        current = heads.get(slot, -1)
        heads[slot] = position
        next_link[position] = current
        best, distance = floor, 0
        query = data[position:position+4]
        wide = maximum >= 8
        if packed and wide:
            packed_query = int.from_bytes(data[position:position+8], "little")
        while current >= 0 and attempts and best < nice:
            counters["predecessors"] += 1
            if bucket_profile is not None:
                bucket_profile['visits'][predecessors] += 1
                bucket_profile['buckets'][slot] += 1
            tail = max(0, best-3) if not packed or best >= 8 else 0
            trailing = not tail or data[current+tail:current+tail+4] == data[position+tail:position+tail+4]
            if tail:
                counters["trailing_tests"] += 1
            size = 0
            if trailing:
                if packed and wide:
                    counters["packed_tests"] += 1
                    other = int.from_bytes(data[current:current+8], "little")
                    delta = packed_query ^ other
                    size = ((delta & -delta).bit_length()-1)//8 if delta else 8
                    if size == 8:
                        counters["extensions"] += 1
                elif data[current:current+4] == query:
                    size = 4
                    counters["extensions"] += 1
                if size == 4 and not packed or size == 4 and not wide or size == 8 and packed:
                    while size < maximum and data[current+size] == data[position+size]:
                        size += 1
            if size > best:
                best, distance = size, position-current
            current = next_link[current]
            attempts -= 1
        return best, distance

    at = 0
    while end-at >= 5:
        length, distance = probe(at, minimum-1, depth)
        if not distance:
            at += 1
            continue
        while True:
            look = length < min(end-at,65) and (early_limit is None or length < early_limit)
            if look:
                counters["lookahead"] += 1
                floor = length if distance <= 4 and length != 4 else length-1
                b, d = probe(at+1,floor,lazy_depth)
                if d and b >= length and 4*(b-length)+distance.bit_length() > d.bit_length()+2:
                    at += 1
                    length, distance = b, d
                    continue
            break
        tokens.append([at, length, distance])
        stop = at + length
        if end-stop >= 5:
            for at in range(at+1+int(look), stop):
                slot = bucket(at)
                if bucket_profile is not None:
                    record_insertion(slot)
                next_link[at] = heads.get(slot, -1)
                heads[slot] = at
                counters["refill"] += 1
        at = stop
    return tokens, dict(counters)


def main():
    inventory = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json")
    left = "quality-round/short-admitted-codebook-groups/worker"
    actors = {"incumbent":left, "libdeflate":"./libdeflate"}
    support = runpy.run_path("quality-round/diagnostic/short-encoding-cost.py")
    blocks = support["blocks"]
    encode_cost = support["encode_cost"]
    source = Path("../compiler/libraries/mechdeflate/mechdeflate.mec").read_text()
    table = re.search(r"lengths := \[(9u8,9u8,9u8[^\]]+)\]",source)[1]
    listed=[int(symbol[:-2]) for symbol in table.split(",")]
    for used in range(257):
        assert initial_floor(bytes(range(min(used,256))) + bytes([255]) * (used == 256)) == max(4, listed[used] if used < 80 else 3)
    for row in json.loads(inventory.read_bytes()):
        if row["name"] not in ("prefix-natural-4096","prefix-natural-8192"):
            continue
        raw = Path(row["input"]).read_bytes()
        prefix = Path(row["prefix"]).read_bytes()
        stream_records = {}
        for label, worker in actors.items():
            full = check_output([worker,row["input"],row["prefix"],str(row["capacity"]),"--verify"])
            assert full.startswith(prefix)
            stream = full[len(prefix):]
            assert zlib.decompress(stream,-15)==raw
            details = blocks(stream,raw)
            assert len(details)==1 and details[0]["kind"]==2
            stream_records[label] = details[0]["tokens"], len(stream), details[0]["bits"]
        plain, first = parse(raw,False)
        packed, second = parse(raw,True)
        assert packed == plain == stream_records["incumbent"][0] == stream_records["libdeflate"][0]
        tested_size = (sum(encode_cost(raw,plain))+7)//8
        assert tested_size == stream_records["libdeflate"][1]
        early = []
        for limit in (6,8,10,12,16,24,32):
            alternative, counts = parse(raw,True,early_limit=limit)
            size = (sum(encode_cost(raw,alternative))+7)//8
            early.append({"limit":limit,"bytes":size,"lookahead":counts["lookahead"],"predecessors":counts["predecessors"]})
        weak = []
        for normal,lazy in ((18,17),(24,17),(30,17),(35,8),(35,12),(35,16)):
            alternative, counts = parse(raw,True,depth=normal,lazy_depth=lazy)
            size = (sum(encode_cost(raw,alternative))+7)//8
            weak.append({"depth":normal,"lazy":lazy,"bytes":size,"predecessors":counts["predecessors"]})
        print(json.dumps({"fixture":row["name"],"bytes":tested_size,"matches":len(plain),
                          "reference":first,"packed":second,"early_accept":early,"bounded_depth":weak},sort_keys=True),flush=True)

    def generated(seed, length):
        random = Random(seed)
        alphabet = min(256, (4,7,9,15,44,45,80,128,256)[seed % 9])
        high = seed % 2
        pieces = [bytes((150*high+random.randrange(alphabet)) % 256 for _ in range(size))
                  for size in (3,4,5,6,7,8,11,13,47,65,125,258)]
        data = bytearray()
        while len(data) < length:
            data.extend(random.choice(pieces))
            if random.randrange(3):
                data.extend(random.choice(pieces)[:random.randrange(17)])
        return bytes(data[:length])

    lengths = (2049,2054,2056,4095,4096,4097,4999,5000,5001,8191,8192,8193,9998,9999)
    cases = 0
    for length in lengths:
        for seed in range(18):
            data = generated(seed,length)
            plain, _ = parse(data, False)
            packed, _ = parse(data, True)
            assert plain == packed, (seed,length)
            cases += 1
    print("Packed and reference model tokens match on",cases,"generated inputs.")

if __name__ == "__main__":
    main()
