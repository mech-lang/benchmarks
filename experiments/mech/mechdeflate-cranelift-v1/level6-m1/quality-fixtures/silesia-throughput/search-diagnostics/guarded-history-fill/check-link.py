"""Check that the new parser's branch leaves the original linked addresses intact."""
from argparse import ArgumentParser
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from subprocess import check_output


def symbols(worker):
    result = {}
    for line in check_output(['/usr/bin/nm', '-n', worker], text=True).splitlines():
        fields = line.split()
        if len(fields) == 3 and fields[1] in ('t', 'T'):
            result[fields[2]] = int(fields[0], 16)
    return result


def word_at(worker, address):
    data = worker.read_bytes()
    count, = unpack_from('<I', data, 16)
    at = 32
    for _ in range(count):
        command, length = unpack_from('<II', data, at)
        if command == 0x19:
            nsects, = unpack_from('<I', data, at+64)
            for index in range(nsects):
                offset = at + 72 + index * 80
                start, size, location = unpack_from('<QQI', data, offset+32)
                if start <= address < start+size:
                    offset = location + address - start
                    word, = unpack_from('<I', data, offset)
                    return word
        at += length
    raise ValueError(f'No section contains {address:#x}')


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('baseline_object', type=Path)
    cli.add_argument('baseline_worker', type=Path)
    cli.add_argument('candidate', type=Path)
    cli.add_argument('--object-tools', type=Path, required=True)
    args = cli.parse_args()
    object_symbols = run_path(str(args.object_tools))['locate_sections_and_symbols']
    _, records, names = object_symbols(args.baseline_object.read_bytes())
    tracked = {name for record, name in zip(records, names, strict=True) if record[2] == 1}
    before, after = symbols(args.baseline_worker), symbols(args.candidate)
    assert tracked <= before.keys() and tracked <= after.keys()
    assert all(before[name] == after[name] for name in tracked)
    entry = after['_mech_compact_checked_phase_270983']
    destination = after['_mech_guarded_history_fill_parser']
    branch = word_at(args.candidate, entry)
    assert branch & 0xfc000000 == 0x14000000
    offset = branch & 0x03ffffff
    if offset >= 1 << 25:
        offset -= 1 << 26
    assert entry + 4*offset == destination
    print(json.dumps({'preserved_linked_text_symbols': len(tracked), 'entry': entry, 'new_body': destination}, indent=2))


if __name__ == '__main__':
    main()
