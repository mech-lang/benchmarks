"""Identify the corresponding parser boundary in a changed CFG."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import blake2b
import json
from pathlib import Path
from runpy import run_path

stage = Path(__file__).resolve().parent
closure = run_path(str(stage.parent / 'scan-region-layout/find-regions.py'))['closure']


def load(path):
    descriptors = {}
    outgoing = {}
    incoming = defaultdict(set)
    for line in path.read_text().splitlines():
        node, cold, status, _, edges, params, operations = line.split('\t')
        node = int(node)
        descriptors[node] = (cold, status, params, tuple(
            operation.split('@', 1)[0] for operation in operations.split(',') if operation
        ))
        outgoing[node] = tuple(int(edge) for edge in edges.split(',') if edge)
        for edge in outgoing[node]:
            incoming[edge].add(node)
    return descriptors, outgoing, incoming


def hash_features(features):
    return blake2b(repr(features).encode(), digest_size=16).hexdigest()


def boundary_labels(descriptors, outgoing, incoming, depths):
    features = {node: hash_features(value) for node, value in descriptors.items()}
    labels = [features]
    for _ in range(depths):
        features = {
            node: hash_features((value, tuple(features[edge] for edge in outgoing[node]),
                                tuple(sorted(features[edge] for edge in incoming[node]))))
            for node, value in features.items()
        }
        labels.append(features)
    return labels


def choices(earlier, current, node):
    for before, after in zip(reversed(earlier), reversed(current), strict=True):
        matches = [candidate for candidate, label in after.items() if label == before[node]]
        if matches:
            return matches
    raise ValueError(f'No matching block for {node}')


def region(start, stop, graph, incoming):
    members = closure(start, stop, graph)
    if not members or next(iter(graph)) in members or not incoming[start] - members:
        return None
    if any(incoming[member] - members for member in members if member != start):
        return None
    return members


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('variant')
    variant = cli.parse_args().variant
    inputs = stage / 'regional-layout'
    old = load(inputs / 'previous/regions.tsv')
    new = load(inputs / variant / 'regions.tsv')
    old_labels = boundary_labels(*old, 5)
    new_labels = boundary_labels(*new, 5)
    prior_start, prior_stop = 198075, 271814
    prior_region = region(prior_start, prior_stop, old[1], old[2])
    assert prior_region is not None and len(prior_region) == 9745
    starts = choices(old_labels, new_labels, prior_start)
    stops = choices(old_labels, new_labels, prior_stop)
    print(f'{len(starts)} possible entries and {len(stops)} continuations', flush=True)
    candidates = []
    for start in starts:
        for stop in stops:
            members = region(start, stop, new[1], new[2])
            if members and 9000 <= len(members) <= 11000:
                candidates.append({'entry': start, 'normal_exit': stop, 'blocks': len(members)})
    print(candidates, flush=True)
    assert len(candidates) == 1
    result = {
        'prior': {'entry': prior_start, 'normal_exit': prior_stop, 'blocks': len(prior_region)},
        variant: candidates[0],
    }
    (inputs / f'{variant}-boundaries.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
