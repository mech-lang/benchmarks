"""Collect and replay the pinned short-copy panel with unmodified v3 binaries."""
import hashlib
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import platform
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from paired_rounds import paired, q, write

BUILDS = ('check23d', 'check24f', 'check24g')
PASSES = ('ascending', 'descending')
ROUNDS = 12
CALLS = 512


def cases(order):
    cases = []
    for spare in (False, True):
        for prefix in (0, 1, 2, 3):
            for size in range(9):
                for level in (6, 12):
                    if level == 12 and size == 8:
                        continue
                    src = b'ABCDEFGH'[:size]
                    pre = b'xyz'[:prefix]
                    cap = 64 if spare else size + prefix + 5
                    header = struct.pack('<7I', size, prefix, cap, level, size, ROUNDS, CALLS)
                    digest = lambda data: hashlib.sha256(data).hexdigest()
                    # One final uncompressed block. Check each role independently.
                    expected = struct.pack('<BHH', 1, size, size ^ 0xffff) + src
                    row = dict(level=level, input_bytes=str(size), prefix_bytes=str(prefix),
                               capacity=str(cap), alt=size, group='lengths',
                               case=f'n{size}-p{prefix}-c{cap}', source=digest(src),
                               prefix=digest(pre), calls=CALLS, rounds=ROUNDS,
                               mech_bytes=str(len(expected)), c_bytes=str(len(expected)),
                               mech_sha=digest(expected), c_sha=digest(expected))
                    cases.append((header + src + pre, row))
    return cases if order == PASSES[0] else cases[::-1]


def workers(base):
    plan = {}
    for label in BUILDS:
        folder = HERE.parent / label
        pin = json.loads((folder / 'pin.json').read_text())['v3']
        q.require(pin['identity'] == q.sha(folder / 'identity.json'), 'identity')
        exe = base / ('worker' + label) / 'paired'
        q.require(q.sha(exe) == pin['worker'], 'worker')
        q.require(q.sha(q.HERE / 'paired.c') == pin['sources']['paired.c'], 'consumer')
        q.require(q.sha(q.MATCHED / 'paired.c') == pin['shared'], 'shared')
        q.require(platform.platform() == pin['os'], 'platform')
        plan[label] = exe
    return plan


def collect(base, out):
    paths = workers(base)
    pins = (HERE / 'pins.txt').read_text().splitlines()
    for label, exe in paths.items():
        q.require(any(p.startswith(f'{label} worker {q.sha(exe)} ') for p in pins), 'pin')
    for order in PASSES:
        data = b''.join(packet for packet, _ in cases(order))
        key = f'{order} {len(cases(order))} {hashlib.sha256(data).hexdigest()}'
        q.require(key in pins, 'inputs')
    out.mkdir()
    for order in PASSES:
        packets = b''.join(packet for packet, _ in cases(order))
        for label in (BUILDS if order == PASSES[0] else BUILDS[::-1]):
            with (out / f'{order}-{label}.txt').open('xb') as raw:
                subprocess.run([paths[label]], input=packets, stdout=raw, check=True)


def replay(folder, out):
    rows = []
    totals = defaultdict(lambda: [0, 0, 0, 0])
    for order in PASSES:
        for label in BUILDS:
            with (folder / f'{order}-{label}.txt').open() as raw:
                for index, (_, row) in enumerate(cases(order)):
                    packet = [next(raw) for _ in range(9 + 4 * ROUNDS)]
                    records = list(q.replay_case(iter(packet), row))
                    times = [{} for _ in range(ROUNDS)]
                    for batch in packet[5:-4]:
                        _, rnd, _, role, n, _, wall, cpu, starts = batch.split()
                        times[int(rnd)][int(role)] = Fraction(int(wall), int(n))
                        t = totals[label, order, q.POLICIES[int(role) % 2],
                                   'Mech' if int(role) < 2 else 'C']
                        t[0] += int(n)
                        t[1] += int(wall)
                        t[2] += int(cpu)
                        t[3] = max(t[3], 1 + int(starts))
                        q.require(int(starts) == 0, 'unexpected thread')
                    for role, result in enumerate(records):
                        pairs = [(r[role], r[role + 2]) for r in times]
                        rows.append(dict(build=label, order=order, position=index,
                                         prefix_bytes=row['prefix_bytes'], capacity=row['capacity'],
                                         **result, **paired(pairs)))
                q.require(next(raw, None) is None, 'extra data')
    out.mkdir()
    write(out / 'ledger.csv', rows)
    write(out / 'totals.csv', [dict(build=k[0], order=k[1], policy=k[2], codec=k[3],
                                   calls=t[0], elapsed_ns=t[1], process_cpu_ns=t[2],
                                   threads=t[3]) for k, t in sorted(totals.items())])


if __name__ == '__main__':
    mode, source, dest = sys.argv[1:]
    {'collect': collect, 'replay': replay}[mode](Path(source), Path(dest))
