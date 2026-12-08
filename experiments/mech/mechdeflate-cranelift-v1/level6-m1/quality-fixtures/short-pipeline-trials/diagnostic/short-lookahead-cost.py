"""Measure the estimated bit cost of shortening lookahead after a long match."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy


support = runpy.run_path(str(Path(__file__).with_name('short-match-refill.py')))
parse = support['parse']
encode_cost = support['encode_cost']
POLICIES = (
    ('two positions', 2, 259, 2),
    ('one position', 1, 259, 1),
    ('zero positions', 0, 259, 0),
    ('one after eight bytes', 2, 8, 1),
    ('zero after eight bytes', 2, 8, 0),
    ('one after sixteen bytes', 2, 16, 1),
    ('zero after sixteen bytes', 2, 16, 0),
    ('zero after thirty-two bytes', 2, 32, 0),
)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    entries = json.loads(args.inventory.read_bytes())
    data = {entry['name']: Path(entry['input']).read_bytes() for entry in entries
            if entry['name'] in ('prefix-natural-1024', 'prefix-natural-1048576', '320-overlap')}
    full = data.pop('prefix-natural-1048576')
    for offset in (1579, 14837, 108431, 316613, 519347, 1006741):
        data[f'text-span-{offset}'] = full[offset:offset+1536]
    outcome = {}
    for name, sample in data.items():
        results = {}
        for label, *policy in POLICIES:
            plan, visits = parse(sample, 1, 1, False, *policy)
            header, payload = encode_cost(sample, plan)
            results[label] = {
                'bytes': (header + payload + 7)//8,
                'header_bits': header,
                'payload_bits': payload,
                'visits': visits,
            }
        if name == 'prefix-natural-1024':
            assert results['two positions']['bytes'] == 466
        outcome[name] = {'input_sha256': sha256(sample).hexdigest(), 'results': results}
        print(name, [(label, item['bytes'], item['visits']['short_probes']) for label, item in results.items()])
    args.output.write_text(json.dumps(outcome, indent=2) + '\n')


if __name__ == '__main__':
    main()
