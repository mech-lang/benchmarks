"""Attribution only for the linked binary identified in pin.json."""
from collections import Counter
from pathlib import Path
import csv

# Mach-O text addresses from objdump -d --no-show-raw-insn sample.
# Each range is half open. The sampled PC can follow the instruction
# responsible for a stall. Never interpret these bins as cycle counts.
RANGES = [
    (0x100007D30, 0x100007D50, 'entry'),
    (0x100007D50, 0x100007E18, 'ranges'),
    (0x100007E18, 0x100007E34, 'cookie'),
    (0x100007E34, 0x100007EBC, 'admission'),
    (0x100007EBC, 0x100007EC4, 'scope_call'),
    (0x100007EF8, 0x100007F28, 'return'),
    (0x100007F30, 0x100007F64, 'debit'),
    (0x100007FBC, 0x100007FD0, 'projection_call'),
    (0x100007FD0, 0x10000800C, 'descriptor'),
    (0x10000800C, 0x10000802C, 'lease'),
    (0x10000802C, 0x100008130, 'copies'),
    (0x100008130, 0x10000815C, 'publication'),
    (0x10000815C, 0x1000081EC, 'copies'),
]
COLUMNS = list(dict.fromkeys(k for _, _, k in RANGES)) + ['other_invoke']
raw = Path(__file__).resolve().parent / 'm1'
expected = {(r['level'], r['case']): int(r['samples'])
            for r in csv.DictReader((raw / 'symbols.csv').open())
            if r['symbol'] == '_mechdeflate_invoke_v1'}
counts = Counter()
with (raw / 'invocation.csv').open('x') as out:
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['level', 'case', *COLUMNS])
    for (level, case), total in expected.items():
        row = Counter()
        for line in (raw / f'{level}-{case}.txt').read_text().splitlines()[3:]:
            try:
                address = int(line, 16)
            except ValueError:
                continue
            if 0x100007D30 <= address < 0x100008208:
                row[next((k for a, b, k in RANGES if a <= address < b), 'other_invoke')] += 1
        if sum(row.values()) != total:
            raise ValueError(case)
        writer.writerow([level, case, *(row[k] for k in COLUMNS)])
        counts.update(row)
for k, n in counts.most_common():
    print(k, n, f'{n/1080:.2f}%')
