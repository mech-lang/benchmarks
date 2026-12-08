"""Estimate token coding costs for bounded match sets on the 81-fixture inputs."""

from bisect import bisect_right
from collections import Counter
from heapq import heapify, heappop, heappush
from pathlib import Path
import json
import itertools
import sys

from deflate_blocks import LENGTH_BASE, LENGTH_EXTRA


DISTANCE_BASE = (1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577)
LSLOTS = [max(0, bisect_right(LENGTH_BASE, n) - 1) for n in range(259)]
DSLOTS = [max(0, bisect_right(DISTANCE_BASE, n) - 1) for n in range(32769)]


def histograms(data, tokens):
    literals = Counter()
    distances = Counter()
    cursor = 0
    extra = 0
    for position, length, distance in tokens:
        literals.update(data[cursor:position])
        lit = LSLOTS[length]
        dist = DSLOTS[distance]
        literals[257 + lit] += 1
        distances[dist] += 1
        extra += LENGTH_EXTRA[lit] + max(0, dist // 2 - 1)
        cursor = position + length
    literals.update(data[cursor:])
    literals[256] += 1
    return literals, distances, extra


def lengths(freq):
    if len(freq) == 1:
        return {next(iter(freq)): 1}
    serial = itertools.count()
    heap = [(n, next(serial), {s: 0}) for s, n in freq.items()]
    heapify(heap)
    while len(heap) > 1:
        a, _, al = heappop(heap)
        b, _, bl = heappop(heap)
        merged = {k: d + 1 for k, d in (al | bl).items()}
        heappush(heap, (a + b, next(serial), merged))
    return heap[0][2] if heap else {}


def bits(data, tokens):
    l, d, extra = histograms(data, tokens)
    return extra + sum(l[k] * w for k, w in lengths(l).items()) + sum(d[k] * w for k, w in lengths(d).items())


def extend(data, at, prior, start, stop):
    while start + 8 <= stop and data[at + start:at + start + 8] == data[prior + start:prior + start + 8]:
        start += 8
    while start < stop and data[at + start] == data[prior + start]:
        start += 1
    return start


def candidates(data, config):
    queues = [dict() for _ in config]
    rows = []
    probes = 0
    for at in range(len(data)):
        limit = min(258, len(data)-at)
        row = {}
        tried = set()
        for (width, count), heads in zip(config, queues):
            if limit < width:
                continue
            key = data[at:at+width]
            prev = heads.get(key, ())
            heads[key] = (at, *prev[:count-1])
            if not prev:
                continue
            for prior in prev:
                if prior in tried or at-prior >= 32768:
                    continue
                tried.add(prior)
                probes += 1
                length = extend(data, at, prior, width, limit)
                distance = at-prior
                if length not in row or distance < row[length]:
                    row[length] = distance
        rows.append(tuple(sorted(row.items())))
    return rows, probes


def price(length, distance, l, d):
    ls = LSLOTS[length]
    ds = DSLOTS[distance]
    return l.get(257+ls, 10) + d.get(ds, 11) + LENGTH_EXTRA[ls] + max(0, ds//2-1)


def plan(data, rows, literals, distances, left_slack):
    n = len(data)
    costs = [0] * (n+1)
    choices = [None] * n
    for i in range(n-1,-1,-1):
        cost = literals.get(data[i], 11) + costs[i+1]
        for length, distance in rows[i]:
            for candidate in range(length, max(3, length-left_slack-1), -1):
                p = price(candidate, distance, literals, distances) + costs[i+candidate]
                if p < cost:
                    choices[i] = (candidate, distance)
                    cost = p
        costs[i] = cost
    at = 0
    output = []
    while at < n:
        chosen = choices[at]
        if chosen is None:
            at += 1
        else:
            length, distance = chosen
            output.append((at,length,distance))
            at += length
    return output


if __name__ == '__main__':
    index = json.loads(Path(sys.argv[1]).read_bytes())
    fixture = next(row for row in index if row['name'] == sys.argv[2])
    data = Path(fixture['input']).read_bytes()
    baseline = json.loads(Path(sys.argv[3]).read_bytes())
    tokens = [tuple(t) for b in baseline for t in b['tokens']]
    literal, distance, _ = histograms(data,tokens)
    l, d = lengths(literal), lengths(distance)
    base = bits(data,tokens)
    print('reference', len(tokens), round(base/8,1), flush=True)
    for config in (((4,1),(8,1)),((4,2),(6,1),(8,1)),((4,4),(6,1),(8,1)),((4,4),(5,2),(8,1)),
                   ((4,8),(8,1)),((4,12),(8,2)),((4,1),(5,1),(6,1),(8,1),(10,1)),((4,16),),((4,35),)):
        row, probes = candidates(data,config)
        for slack in (0,2):
            selected = plan(data,row,l,d,slack)
            quality = bits(data,selected)
            print(config,slack,'probes',probes,'matches',len(selected),'bytes',round(quality/8,1),'relative',round(quality/base,4),flush=True)
