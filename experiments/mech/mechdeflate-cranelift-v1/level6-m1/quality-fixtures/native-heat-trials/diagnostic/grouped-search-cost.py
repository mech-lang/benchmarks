"""Count exact candidate reads replaced by grouped and cached suffixes."""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import runpy


def parse(data, minimum, groups=0, cached=0, cached_tag=0, distance_floor=False, bloom_width=0):
    end = len(data)
    buckets = {}
    predecessors = [None] * end
    counters = Counter()

    def group(position):
        byte = data[position+4]
        return byte & 1 if groups == 2 else min(byte & 3, 2)

    def bloom(position):
        extra = int.from_bytes(data[position+4:position+bloom_width], 'little')
        mixed = (extra * 506832829) & 0xffffffff
        return 1 << (mixed >> 28)

    def index(position):
        mixed = int.from_bytes(data[position:position+4], 'little') * 506832829
        bucket = (mixed & 0xffffffff) >> 16 if position else 0
        older, rank, lanes, summary = buckets.get(bucket, (-1, 0, (-1,) * groups, 0))
        predecessors[position] = (older, rank, lanes, summary)
        if groups:
            lane = group(position)
            lanes = lanes[:lane] + (position,) + lanes[lane+1:]
        if bloom_width and end-position >= bloom_width:
            summary |= bloom(position)
        buckets[bucket] = (position, rank+1, lanes, summary)
        counters['indexed'] += 1
        return predecessors[position]

    def probe(position, floor, attempts, pending=None):
        remaining = end - position
        if remaining < 5:
            return floor, 0
        counters['probes'] += 1
        nice = min(remaining, 65)
        maximum = min(remaining, 258)
        wide = remaining >= 8
        best, distance = floor, 0
        older, rank, lanes, summary = index(position)
        if distance_floor and pending and older >= 0:
            length, prior_distance = pending
            price_difference = (position-older).bit_length()-prior_distance.bit_length()+2
            gain = max(0, price_difference//4+1)
            enough = length+gain
            best = maximum if enough > maximum else max(floor, min(enough, nice)-1)
            counters['raised_lazy_floor'] += best > floor
            counters['skipped_lazy_probe'] += best >= nice
        lower = max(0, rank-attempts)
        lane = group(position) if groups else -1
        check = bool(bloom_width and wide)
        required = bloom(position) if check else 0
        while rank > lower and older >= 0 and best < nice:
            if check and best+1 >= bloom_width:
                counters['summary_checks'] += 1
                if not (summary & required):
                    counters['negative_summaries'] += 1
                    break
            check = False
            candidate = lanes[lane] if groups and wide and best >= 4 else older
            if candidate < 0:
                counters['skipped_ranks'] += rank-lower
                break
            older, candidate_rank, lanes, summary = predecessors[candidate]
            counters['skipped_ranks'] += rank-max(candidate_rank+1,lower)
            rank = candidate_rank
            if candidate_rank < lower:
                break
            counters['visited'] += 1
            if cached_tag and wide and best >= 4:
                if (data[position+4] ^ data[candidate+4]) & cached_tag:
                    counters['cached_rejects'] += 1
                    continue
            if cached and wide and best >= 4:
                count = min(best+1, 4+cached)
                if data[position+4:position+count] != data[candidate+4:candidate+count]:
                    counters['cached_rejects'] += 1
                    continue
            tail = best-3 if wide and best >= 8 else 0
            if tail:
                counters['ending_reads'] += 1
                if data[position+tail:position+tail+4] != data[candidate+tail:candidate+tail+4]:
                    continue
            counters['prefix_reads'] += 1
            width = 8 if wide else 4
            size = 0
            while size < maximum and data[position+size] == data[candidate+size]:
                size += 1
            if size >= width:
                counters['extended'] += 1
            if size > best:
                best, distance = size, position-candidate
                check = bool(bloom_width and wide)
        return best, distance

    tokens = []
    at = 0
    while end-at >= 5:
        length, distance = probe(at, minimum-1, 35)
        if not distance:
            at += 1
            continue
        while length < min(end-at, 65):
            floor = length if distance <= 4 and length != 4 else length-1
            new_length, new_distance = probe(at+1, floor, 17, (length, distance))
            if not new_distance or new_length < length:
                break
            if 4*(new_length-length)+distance.bit_length() <= new_distance.bit_length()+2:
                break
            at += 1
            length, distance = new_length, new_distance
        tokens.append([at, length, distance])
        stop = at+length
        if end-stop >= 5:
            first = at+1+int(length < min(end-at, 65))
            for interior in range(first, stop):
                index(interior)
        at = stop
    return tokens, counters


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('inventory', type=Path)
    cli.add_argument('--include-bloom',action='store_true')
    args = cli.parse_args()
    base = runpy.run_path(str(Path(__file__).with_name('medium-reference-cost.py')))
    trials = {'reference': {}, 'grouped_fifth': {'groups':2}, 'grouped_fifth_three': {'groups':3},
              'cached_fifth': {'cached':1}, 'cached_sixth': {'cached':2},
              'cached_two_bit_tag': {'cached_tag':3},
              'distance_floor': {'distance_floor':True}}
    if args.include_bloom:
        trials.update({f'bloom_{width}':{'bloom_width':width} for width in (5,6,7,8)})
    result = {}
    for fixture in json.loads(args.inventory.read_bytes()):
        size = fixture['input_bytes']
        if not 2048 < size < 10000:
            continue
        data = Path(fixture['input']).read_bytes()
        tokens, counts = base['parse'](data, True)
        case = fixture['name']
        result[case] = {}
        for label, settings in trials.items():
            actual, counters = parse(data, base['initial_floor'](data), **settings)
            assert actual == tokens, (case, label)
            result[case][label] = dict(counters)
        assert result[case]['reference'].get('visited',0) == counts.get('predecessors',0)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
