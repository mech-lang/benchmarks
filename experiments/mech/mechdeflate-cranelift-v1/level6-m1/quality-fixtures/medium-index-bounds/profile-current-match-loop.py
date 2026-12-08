"""Sample the frozen regular-fixture workers and save their hottest native ranges."""

from argparse import ArgumentParser
from pathlib import Path
import gzip
import json
import re
from subprocess import PIPE, Popen, run


def run_worker(binary, fixture, output):
    arguments = [binary, fixture['input'], fixture['prefix'], str(fixture['capacity'])]
    with Popen(arguments, stdin=PIPE, stdout=PIPE) as worker:
        try:
            assert worker.stdout.readline() == b'READY\n'
            worker.stdin.write(b'5\n')
            worker.stdin.flush()
            assert worker.stdout.readline()
            worker.stdin.write(b'250\n')
            worker.stdin.flush()
            result = run(['/usr/bin/sample', str(worker.pid), '2', '1', '-file', output], capture_output=True, text=True)
            if result.returncode != 0:
                raise RuntimeError(result.stderr.strip())
            assert worker.stdout.readline()
            worker.stdin.write(b'0\n')
            worker.stdin.flush()
            assert worker.wait() == 0
        finally:
            if worker.poll() is None:
                worker.terminate()
                worker.wait()


def symbol_range(binary, name):
    result = run(['/usr/bin/nm', '-nm', binary], capture_output=True, check=True, text=True)
    text_symbols = [(int(row.split()[0], 16), row.split()[-1])
                    for row in result.stdout.splitlines() if '(__TEXT,__text)' in row]
    start = next(address for address, symbol in text_symbols if symbol == f'_{name}')
    stop = min(address for address, _ in text_symbols if address > start)
    layout = run(['/usr/bin/otool', '-l', binary], capture_output=True, check=True, text=True)
    image = int(re.search(r'segname __TEXT\s+vmaddr (0x[0-9a-f]+)', layout.stdout)[1], 16)
    return start, stop, image


def match_offsets(report, name, geometry):
    rows = report.read_text().split('Total number in stack', 1)[0].splitlines()
    pattern = re.compile(r'^\s*[+!:\| ]*(\d+) ' + re.escape(name) + r'\s+.*?\+ ([\d,]+)')
    unresolved = re.compile(r'^\s*[+!:\| ]*(\d+) \?\?\? .*?load address 0x[0-9a-f]+ \+ (0x[0-9a-f]+)')
    start, stop, image = geometry
    matches = []
    for row in rows:
        line = pattern.search(row)
        if line:
            count, addresses = line.groups()
            matches.append((int(count), [int(value) for value in addresses.strip(',').split(',')]))
        elif line := unresolved.search(row):
            count, offset = line.groups()
            address = image + int(offset, 16)
            if start <= address < stop:
                matches.append((int(count), [address - start]))
    return sorted(matches, reverse=True)


def report_disassembly(binary, offsets, name, address):
    instruction = run(['/usr/bin/otool', '-tv', binary], capture_output=True, check=True, text=True)
    detail = []
    windows = []
    for hits, entries in offsets[:6]:
        for offset in entries[:2]:
            windows.append((address + offset - 28, address + offset + 36))
        detail.append({'samples': hits, 'offsets': entries, 'symbol': name})
    selected = []
    for row in instruction.stdout.splitlines():
        relative = re.match(r'^([0-9a-f]{16})\s', row)
        if relative and any(begin <= int(relative[1], 16) < end for begin, end in windows):
            selected.append(row)
    return {'regions': detail, 'instructions': selected}


def main():
    parser = ArgumentParser(__doc__)
    for name in ('fixture_index', 'mech_worker', 'libdeflate_worker', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    folder = args.output
    folder.mkdir(parents=True, exist_ok=True)
    fixture = next(row for row in json.loads(args.fixture_index.read_text()) if row['name'] == 'prefix-natural-1048576')
    result = {}
    for label, binary, name in (
        ('mech', args.mech_worker.resolve(), 'mech_compact_closed_v2'),
        ('libdeflate', args.libdeflate_worker.resolve(), 'deflate_compress_lazy'),
    ):
        report = folder/f'{label}.txt'
        if not report.is_file():
            run_worker(binary, fixture, report)
        geometry = symbol_range(binary, name)
        offsets = match_offsets(report, name, geometry)
        assert offsets, name
        result[label] = report_disassembly(binary, offsets, name, geometry[0])
        (folder/f'{label}.txt.gz').write_bytes(gzip.compress(report.read_bytes(), mtime=0))
    (folder/'disassembly.json').write_text(json.dumps(result, indent=2) + '\n')
    for label, row in result.items():
        print(label, row['regions'][:3], flush=True)


if __name__ == '__main__':
    main()
