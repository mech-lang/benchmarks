"""Give a larger Cranelift parser its own text range while keeping earlier function addresses."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from

MACH_HEADER_SIZE = 32
RELOC_SIZE = 8
NLIST_SIZE = 16
ARM64_BRANCH = 0x14000000


def align(value, boundary):
    return (value + boundary - 1) & -boundary


def read_commands(data):
    at = MACH_HEADER_SIZE
    commands = {}
    _, _, _, kind, count = unpack_from('<5I', data)
    assert kind == 1
    for _ in range(count):
        command, size = unpack_from('<II', data, at)
        commands[command] = at
        at += size
    assert set(commands) == {0x19, 2, 0xB}
    return commands, at


def append(data, earlier, new, original_refs, new_refs, lookup):
    commands, end_commands = read_commands(data)
    segment, symtab, dysymtab = [commands[tag] for tag in (0x19, 2, 0xB)]
    text, symbols, names = lookup(data)
    address, orig_size, fileoff, alignment, reloc_at, reloc_count, section = text
    assert (address, alignment, section) == (0, 7, 1)
    assert end_commands <= fileoff
    begin = symbols[names.index('_mech_compact_checked_phase_270983')][-1]
    assert data[fileoff+begin:fileoff+begin+len(earlier)] == earlier
    assert Counter(original_refs.values()) == Counter(new_refs.values())
    assert 0 not in original_refs and len(new) % 4 == 0

    const = segment + 72 + 80
    assert data[const:const+16].rstrip(b'\0') == b'__const'
    caddr, csize, coff, _, creloc, ccount = unpack_from('<QQ4I', data, const+32)
    assert (caddr, coff, creloc, ccount) == (orig_size, fileoff + orig_size, 0, 0)
    assert coff + csize <= reloc_at
    _, vmsize, segment_offset, segment_size = unpack_from('<4Q', data, segment+24)
    assert segment_offset == fileoff and reloc_at >= fileoff + segment_size

    sym_at, count, str_at, str_size = unpack_from('<4I', data, symtab + 8)
    local_start, locals_, ext_start, exts, und_start, unds, *rest = unpack_from('<18I', data, dysymtab+8)
    assert (local_start, ext_start, und_start, count) == (0, locals_, locals_+exts, locals_+exts+unds)
    assert all(word == 0 for word in rest)
    assert sym_at == reloc_at + reloc_count * RELOC_SIZE
    assert str_at == sym_at + count * NLIST_SIZE and str_at + str_size == len(data)
    new_symbol = '_mech_guarded_history_fill_parser'
    assert new_symbol not in names
    new_index = locals_
    body_start = align(orig_size, 1 << alignment)
    extra = align(body_start - orig_size + len(new), 1 << alignment)
    extra_relocations = len(new_refs) + 1
    relocation_bytes = extra_relocations * RELOC_SIZE

    def remap_symbol(flags):
        index = flags & 0xFFFFFF
        assert flags & (1 << 27) and index < count
        return flags + (index >= new_index)

    records = []
    flags_by_ref = {}
    pinned = set()
    for index in range(reloc_count):
        offset, raw = unpack_from('<II', data, reloc_at + index*RELOC_SIZE)
        flags = remap_symbol(raw)
        assert offset != begin and offset < orig_size
        if begin < offset < begin + len(earlier):
            ref = original_refs[offset-begin]
            assert raw >> 28 == ref[2]
            assert flags_by_ref.setdefault(ref, flags) == flags
            pinned.add(offset-begin)
        records.append((offset, flags))
    assert pinned == original_refs.keys()
    records.extend((body_start + offset, flags_by_ref[reference])
                   for offset, reference in new_refs.items())
    branch_flags = (2 << 28) | (1 << 27) | (2 << 25) | (1 << 24) | new_index
    records.append((begin, branch_flags))
    assert len(records) == len({offset for offset, _ in records})
    relocs = b''.join(pack('<II', offset, flags) for offset, flags in sorted(records, reverse=True))

    updated_symbols = []
    for name, kind, sect, desc, value in symbols:
        if sect == 2:
            value += extra
        updated_symbols.append(pack('<IBBHQ', name, kind, sect, desc, value))
    updated_symbols.insert(new_index, pack('<IBBHQ', str_size, 0x0E, 1, 0, body_start))
    suffix = new_symbol.encode() + b'\0'
    suffix = suffix.ljust(align(len(suffix), 4), b'\0')

    header = bytearray(data[:fileoff])
    pack_into('<Q', header, segment+32, vmsize+extra)
    pack_into('<Q', header, segment+48, segment_size+extra)
    text_start = segment + 72
    pack_into('<Q', header, text_start+40, orig_size+extra)
    pack_into('<II', header, text_start+56, reloc_at+extra, reloc_count+extra_relocations)
    pack_into('<Q', header, const+32, caddr+extra)
    pack_into('<I', header, const+48, coff+extra)
    pack_into('<4I', header, symtab+8,
              sym_at+extra+relocation_bytes, count+1,
              str_at+extra+relocation_bytes+NLIST_SIZE, str_size+len(suffix))
    pack_into('<6I', header, dysymtab+8, local_start, locals_+1, ext_start+1, exts, und_start+1, unds)

    text_bytes = bytearray(data[fileoff:coff])
    pack_into('<I', text_bytes, begin, ARM64_BRANCH)
    text_bytes.extend(bytes(body_start - orig_size))
    text_bytes.extend(new)
    text_bytes.extend(bytes(orig_size+extra-len(text_bytes)))
    packed = bytes(header + text_bytes) + data[coff:reloc_at] + relocs
    packed += b''.join(updated_symbols) + data[str_at:] + suffix
    assert len(packed) == len(data) + extra + relocation_bytes + NLIST_SIZE + len(suffix)

    new_text, new_symbols, new_names = lookup(packed)
    assert new_text[:6] == (address, orig_size+extra, fileoff, alignment,
                            reloc_at+extra, reloc_count+extra_relocations)
    observed = {name: symbol for name, symbol in zip(new_names, new_symbols, strict=True)}
    for name, symbol in zip(names, symbols, strict=True):
        # Existing text locations and symbol attributes are byte-identical.
        expected = (*symbol[:-1], symbol[-1] + extra) if symbol[2] == 2 else symbol
        assert observed[name] == expected
    assert observed[new_symbol][-1] == body_start
    return packed, {
        'entry': begin, 'body_offset': body_start, 'body_bytes': len(new),
        'appended_text_bytes': extra, 'body_relocations': len(new_refs),
        'existing_text_symbols': sum(symbol[2] == 1 for symbol in symbols),
        'object_sha256': sha256(packed).hexdigest(),
    }


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('baseline', type=Path)
    cli.add_argument('baseline_region', type=Path)
    cli.add_argument('candidate_region', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--object-tools', type=Path, required=True)
    args = cli.parse_args()
    helpers = run_path(str(args.object_tools))
    load_relocs = helpers['read_region_relocations']
    packed, metadata = append(
        args.baseline.read_bytes(),
        (args.baseline_region / 'region.bin').read_bytes(),
        (args.candidate_region / 'region.bin').read_bytes(),
        load_relocs(args.baseline_region / 'region.relocs'),
        load_relocs(args.candidate_region / 'region.relocs'),
        helpers['locate_sections_and_symbols'],
    )
    args.output.write_bytes(packed)
    print(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
