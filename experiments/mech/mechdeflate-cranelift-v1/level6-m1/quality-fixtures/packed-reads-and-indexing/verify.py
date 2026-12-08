"""Exercise normal reads, exact bounds, and both checked failure paths."""

import json
from pathlib import Path
from subprocess import run


stage = Path(__file__).resolve().parent
records = {}
for mode, width in (('dynamic', 4), ('row', 4), ('short-guard', 3)):
    accepted = 0
    rejected = 0
    baseline = stage / mode / 'worker'
    candidate = stage / (mode + '-candidate') / 'worker'
    for size in range(13):
        data = bytes((41 * i + 11) % 256 for i in range(size))
        (stage / 'input').write_bytes(data)
        for start in sorted({0, 1, max(0, size - 4), max(0, size - 3), 255}):
            for steps in (0, 1, 3):
                prefix = bytes((start, steps))
                (stage / 'prefix').write_bytes(prefix)
                arguments = [stage / 'input', stage / 'prefix', '64', '--verify']
                old, new = [run([worker, *arguments], capture_output=True) for worker in (baseline, candidate)]
                context = (mode, size, start, steps)
                assert (new.returncode, new.stdout, new.stderr) == (old.returncode, old.stdout, old.stderr), context
                accessible = [i for i in range(start, start + steps) if i <= size - width]
                if (steps and size < width) or any(i + 4 > size for i in accessible):
                    assert new.returncode != 0 and not new.stdout, context
                    rejected += 1
                else:
                    total = 0
                    for index in accessible:
                        total ^= int.from_bytes(data[index:index + 4], 'little')
                    assert new.returncode == 0 and new.stdout == prefix + total.to_bytes(8, 'little'), context
                    accepted += 1
    records[mode] = {'accepted': accepted, 'rejected_with_same_error': rejected}
(stage / 'verified.json').write_text(json.dumps(records, indent=2) + '\n')
print(records)
