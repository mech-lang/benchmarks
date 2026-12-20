"""Report changes from a previous short panel on both sides of the comparison."""
import csv
from pathlib import Path
import sys


def indexed(directory, label):
    with (directory / 'ledger.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['build'] == label]
    fields = ('order', 'position', 'case', 'level', 'policy', 'input_bytes', 'prefix_bytes', 'capacity')
    keyed = {tuple(r[k] for k in fields): r for r in rows}
    if len(rows) != 544 or len(keyed) != len(rows):
        raise ValueError(label)
    return fields, keyed


def compare(old_path, old, new_path, new, output):
    fields, previous = indexed(old_path, old)
    _, current = indexed(new_path, new)
    if current.keys() != previous.keys():
        raise ValueError('inventory')
    data = []
    for key, a in previous.items():
        b = current[key]
        result = dict(zip(fields, key))
        for peer in ('mech', 'c'):
            for metric in ('ns', 'cpu_ns', 'threads'):
                field = peer + '_' + metric
                result[old + '_' + field] = a[field]
                result[new + '_' + field] = b[field]
                result['change_' + field] = float(b[field]) - float(a[field])
        for k in ('pass', 'paired_pass', 'median_delta_ns'):
            result[old + '_' + k] = a[k]
            result[new + '_' + k] = b[k]
        data.append(result)
    with output.open('x') as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(data)


if __name__ == '__main__':
    _, old_path, old, new_path, new, output = sys.argv
    compare(Path(old_path), old, Path(new_path), new, Path(output))
