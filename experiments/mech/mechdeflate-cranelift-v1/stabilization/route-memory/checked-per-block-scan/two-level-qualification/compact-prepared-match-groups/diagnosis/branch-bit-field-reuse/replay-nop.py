from hashlib import sha256
from pathlib import Path
import json
import struct
import subprocess
import sys

src = Path(sys.argv[1])
dst = Path(sys.argv[2])
buf = bytearray(src.read_bytes())
assert buf[:4] == b'\xcf\xfa\xed\xfe'
assert struct.unpack_from('<I', buf, 4)[0] == 0x100000c
commands, offset = struct.unpack_from('<I', buf, 16)[0], 32
text_section = None
for _ in range(commands):
    tag, size = struct.unpack_from('<II', buf, offset)
    if tag == 0x19:
        count = struct.unpack_from('<I', buf, offset + 64)[0]
        for number in range(count):
            section = offset + 72 + 80 * number
            sectname, segment, address, length, fileoff = struct.unpack_from('<16s16sQQI', buf, section)
            if sectname.rstrip(b'\x00') == b'__text':
                assert segment.rstrip(b'\x00') == b'__TEXT' and text_section is None
                text_section = (address, length, fileoff)
    offset += size
base, length, start = text_section
name = '_mech_compact_numeric_3447_single_literals'
listing = subprocess.check_output(['otool', '-tv', str(src)], text=True)
lines = listing.split(f"{name}:\n", 1)[1].splitlines()
body = {}
for line in lines:
    column = line.split(None, 1)
    if len(column) != 2:
        break
    try:
        address = int(column[0], 16)
    except ValueError:
        break
    body[address] = column[1]
def word(address):
    assert base <= address <= base + length - 4
    return struct.unpack_from('<I', buf, start + address - base)[0]
def target(address, bits, shift):
    encoding = word(address)
    signed = (encoding >> shift) & ((1 << bits) - 1)
    signed -= (signed >> (bits - 1)) << bits
    return address + signed * 4

first = 0x2390
assert body[first] == 'ubfx\tx1, x12, #32, #9'
assert all(word(candidate) == word(first) for candidate in (0x239c, 0x23b0))
assert body[0x2394] == 'cmp\tx1, #0x1'
assert body[0x2398].startswith('b.eq\t') and target(0x2398, 19, 5) == 0x2428
assert body[0x23a0] == 'cmp\tx1, x9'
assert body[0x23a4].startswith('b.lo\t') and target(0x23a4, 19, 5) == 0x23b0
assert body[0x23ac].startswith('b\t') and target(0x23ac, 26, 0) == 0x23b8
predecessors = {candidate: [] for candidate in (0x239c, 0x23b0)}
for address, instruction in body.items():
    op = instruction.split()[0]
    edges = []
    if op == 'b':
        edges.append(target(address, 26, 0))
    elif op.startswith(('b.', 'cb', 'tb')):
        edges.extend((address + 4, target(address, 14 if op.startswith('tb') else 19, 5)))
    elif op not in ('ret', 'udf', 'br', 'brk'):
        edges.append(address + 4)
    for edge in edges:
        if edge in predecessors:
            predecessors[edge].append(address)
assert predecessors == {0x239c: [0x2398], 0x23b0: [0x23a4]}, predecessors
changed = {}
for at in predecessors:
    changed[f"{at:#x}"] = f"{word(at):08x}"
    struct.pack_into('<I', buf, start + at - base, 0xd503201f)
dst.write_bytes(buf)
record = {
    'symbol': name, 'old_sha256': sha256(src.read_bytes()).hexdigest(),
    'new_sha256': sha256(buf).hexdigest(), 'replaced_with_nop': changed,
    'predecessors': {f"{a:#x}": [f"{b:#x}" for b in sites] for a, sites in predecessors.items()},
}
(dst.parent / 'instruction-receipt.json').write_text(json.dumps(record, indent=2) + '\n')
