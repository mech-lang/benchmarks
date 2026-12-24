"""Reproduce application LOC for the 25 retained and five additional Blood programs."""
import argparse
import json
from pathlib import Path

if __package__:
    from . import blood_counts as base
else:
    import blood_counts as base


PACKET = Path('experiments/blood/0.0.19/m3-v2')
REPORT = PACKET / 'source-counts.json'
TUNED = ('binarytrees', 'fannkuchredux', 'fasta', 'pidigits', 'spectralnorm')
# The additional comparison is a GMP declaration. Its call in digits still counts.
GMP_HASH = '1e4a1be05caa7d15b8db9cee469bee3dd889d1a5c8cfa2bb0e3300d11ebf9561'


def tuned_unit(root, benchmark):
    path = PACKET / 'source/fast' / (benchmark + '.blood')
    raw = (root / path).read_bytes()
    counts, expansions = base.count(raw.decode('utf-8'))
    result = dict(path=path.as_posix(), sha256=base.sha(raw),
                  normalized_loc=sum(counts.values()), physical_loc=len(counts),
                  expansions=expansions, normalizer_review_status='source-specific-review')
    if benchmark == 'pidigits':
        lines = raw.splitlines(keepends=True)
        first = lines.index(b'priv extern service Gmp {\n')
        last = lines.index(b'}\n', first)
        if base.sha(b''.join(lines[first:last + 1])) != GMP_HASH:
            raise ValueError('GMP binding changed, review application boundary')
        support = sum(counts[i] for i in range(first + 1, last + 2))
        result.update(full_normalized_loc=result['normalized_loc'], full_physical_loc=len(counts),
                      support_line_ranges=[dict(start=first + 1, end=last + 1)],
                      support_loc=support, support_physical_loc=last - first + 1,
                      source_specific_review='Only the reusable GMP service declarations are excluded. '
                      'Initialization, resource cleanup, arithmetic and output all count.')
        result['normalized_loc'] = result['application_loc'] = sum(counts.values()) - support
        result['physical_loc'] = result['application_physical_loc'] = len(counts) - result['support_physical_loc']
    return result


def generate(root=base.ROOT):
    # Bind the original review and check its counts again without replacing it.
    original = (root / PACKET.parent / 'source-counts.json').read_bytes()
    prior = json.loads(original)
    if (prior['counter_sha256'] != base.sha((root / 'tools/qualification/blood_counts.py').read_bytes())
            or prior['rule'] != base.RULE or prior['status'] != 'REVIEWED_EXACT_SOURCES'):
        raise ValueError('Original Blood source review changed')
    units = {v + '-' + b: base.unit(v, b)
             for v in ('fast', 'compact', 'author')
             for b in (base.AUTHOR_WORKLOADS if v == 'author' else base.WORKLOADS)}
    if units != prior['units']:
        raise ValueError('Retained Blood source counts differ from the original review')
    units.update({'tuned-' + b: tuned_unit(root, b) for b in TUNED})
    return dict(schema='blood-source-counts.v2', status=prior['status'], rule=base.RULE,
                counter_sha256=base.sha((root / 'tools/qualification/blood_m3_counts.py').read_bytes()),
                base_counter_sha256=prior['counter_sha256'], base_report_sha256=base.sha(original),
                scope=prior['scope'], units=units)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify without writing')
    args = parser.parse_args()
    report = generate()
    rendered = json.dumps(report, indent=2) + '\n'
    target = base.ROOT / REPORT
    if args.check:
        if target.read_text() != rendered:
            raise SystemExit('Blood M3 source-count report differs from sources or counter')
    else:
        target.write_text(rendered)
    print(len(report['units']), 'Blood sources verified')
    for benchmark in TUNED:
        unit = report['units']['tuned-' + benchmark]
        print(benchmark, unit['normalized_loc'], unit['physical_loc'])


if __name__ == '__main__':
    main()
