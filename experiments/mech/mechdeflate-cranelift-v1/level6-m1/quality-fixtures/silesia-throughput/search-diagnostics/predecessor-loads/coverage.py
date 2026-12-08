"""Count safe single-suffix exits on the same prepared Level 6 probes."""

from argparse import ArgumentParser
from collections import Counter
from ctypes import addressof, create_string_buffer
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path


WINDOW = 32768
SPAN = 2 * WINDOW
MINIMUM_GAPS = (0, 4096, 8192, 16384)
ANCHOR_WIDTHS = (5, 6)
HASH_BITS = 16
MULTIPLIER = 0x9E3779B197F4A7C15


def earlier_prefixes(data, positions):
    heads = {width: [-WINDOW] * (1 << HASH_BITS) for width in ANCHOR_WIDTHS}
    exact = {width: {} for width in ANCHOR_WIDTHS}
    history = {}
    for position in range(max(positions, default=-1) + 1):
        word = int.from_bytes(data[position:position + max(ANCHOR_WIDTHS)], "little")
        observed = {}
        for width in ANCHOR_WIDTHS:
            key = word & ((1 << (8 * width)) - 1)
            slot = ((key * MULTIPLIER) >> (64 - HASH_BITS)) & ((1 << HASH_BITS) - 1)
            if position in positions:
                observed[width] = (position - exact[width].get(key, -WINDOW) >= WINDOW,
                                   position - heads[width][slot] >= WINDOW)
            exact[width][key] = position
            heads[width][slot] = position
        if observed:
            history[position] = observed
    return history


def count_visits(gaps, at, first, budget):
    retired = 0
    while first < WINDOW and retired < budget:
        retired += 1
        first += gaps[at - first]
    return retired


def examine(data, gaps, reference, anchors):
    batch, expected, visits, _ = reference["queries"](data, gaps)
    prefix = reference["prefix"]
    counters = {minimum: Counter() for minimum in MINIMUM_GAPS}
    prefixes = earlier_prefixes(data, set(batch[0::4])) if anchors else {}
    anchor_counts = {width: Counter() for width in ANCHOR_WIDTHS}
    for query, actual in enumerate(expected):
        at, first, budget, mask = batch[query * 4:query * 4 + 4]
        suffix_at = at + mask.bit_length() // 8 - 4
        suffix_gap = gaps[suffix_at]
        assert 0 < suffix_gap < WINDOW and at - suffix_gap >= 0
        earlier = suffix_gap + gaps[suffix_at - suffix_gap]
        rejected = earlier >= WINDOW and (
            suffix_gap < first or (prefix(data, at - suffix_gap) ^ prefix(data, at)) & 0xFFFFFFFF != 0
        )
        if rejected:
            assert actual == 0
        retired = count_visits(gaps, at, first, budget) if rejected else 0
        for minimum, count in counters.items():
            if suffix_gap >= minimum:
                count["checked"] += 1
                count["sole_suffix"] += earlier >= WINDOW
                count["rejected"] += rejected
                count["avoided_visits"] += retired
        if anchors:
            for width in ANCHOR_WIDTHS:
                if mask.bit_length() < 8 * width:
                    continue
                count = anchor_counts[width]
                count["queries"] += 1
                exact_absent, hash_absent = prefixes[at][width]
                if exact_absent:
                    assert actual == 0
                    absent_visits = retired if rejected else count_visits(gaps, at, first, budget)
                    count["exact_absent"] += 1
                    count["exact_avoided_visits"] += absent_visits
                    if hash_absent:
                        count["hash_absent"] += 1
                        count["hash_avoided_visits"] += absent_visits
                else:
                    assert not hash_absent
    return len(expected), visits, counters, anchor_counts


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--longer-prefixes", action="store_true")
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    sample = root / "paired-history-refill"
    rows = run_path(str(sample / "prototype.py"))["Rows"]
    reference = run_path(str(sample / "probe.py"))
    link = run_path(str(root / "linear-history-refill/check-refill.py"))["kernel_function"]
    args.output.mkdir()
    refill, pins = link(args.output, sample / "one-predecessor/native")
    results = {}
    for name in ("mr", "x-ray", "mozilla", "webster", "ooffice"):
        content = (args.corpus / name).read_bytes()
        spans = {}
        totals = {minimum: Counter() for minimum in MINIMUM_GAPS}
        longer = {width: Counter() for width in ANCHOR_WIDTHS}
        all_queries, all_visits = 0, 0
        for index in range(6):
            start = (len(content) // SPAN - 2) * index // 5 * SPAN
            data = content[start:start + SPAN + 8]
            source = create_string_buffer(data)
            heads, gaps = rows(False), rows(False)
            refill(addressof(source), heads.address, gaps.address, 0, WINDOW)
            heads.rebase()
            refill(addressof(source), heads.address, gaps.address, WINDOW, WINDOW)
            queries, visits, counts, anchor_counts = examine(data, gaps.long, reference, args.longer_prefixes)
            all_queries += queries
            all_visits += visits
            for minimum in MINIMUM_GAPS:
                totals[minimum].update(counts[minimum])
            for width in ANCHOR_WIDTHS:
                longer[width].update(anchor_counts[width])
            spans[start] = {"queries": queries, "visits": visits, "thresholds": counts}
        results[name] = {"input_sha256": sha256(content).hexdigest(), "spans": spans,
                         "queries": all_queries, "visits": all_visits, "thresholds": totals}
        if args.longer_prefixes:
            results[name]["longer_prefixes"] = longer
    print(json.dumps({"refill": pins, "files": results}, indent=2))


if __name__ == "__main__":
    main()
