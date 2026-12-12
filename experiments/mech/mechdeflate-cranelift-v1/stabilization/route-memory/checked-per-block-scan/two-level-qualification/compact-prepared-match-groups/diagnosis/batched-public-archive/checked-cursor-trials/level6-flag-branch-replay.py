"""Compare equivalent AArch64 test branches with their adjacent CSET flags."""
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack_into, unpack_from
from subprocess import check_output
import sys

source, output, note = map(Path, sys.argv[1:])
original = source.read_bytes()
candidate = bytearray(original)
header = unpack_from("<IiiIIIII", candidate)
assert header[0] == 0xFEEDFACF and header[1] == 0x0100000C and header[3] == 1
offset = 32
text = None
for _ in range(header[4]):
    command, width = unpack_from("<II", candidate, offset)
    if command == 0x19:
        sections, = unpack_from("<I", candidate, offset + 64)
        for index in range(sections):
            at = offset + 72 + 80 * index
            name, segment, address, size, start, _, reloc, count = unpack_from("<16s16sQQIIII", candidate, at)
            if name.rstrip(b"\0") == b"__text" and segment.rstrip(b"\0") == b"__TEXT":
                assert text is None
                text = (address, size, start, reloc, count)
    offset += width
base, size, start, reloc, count = text
assert size % 4 == 0
relocated = {unpack_from("<i", original, reloc + i * 8)[0] + base for i in range(count)}
symbols = {}
for line in check_output(["nm", "-an", source], text=True).splitlines():
    match = re.fullmatch(r"([0-9a-f]{16}) [tT] (\S+)", line.strip())
    if match:
        symbols[match[2]] = int(match[1], 16)

def signed(word, shift, width):
    bits = (word >> shift) & ((1 << width) - 1)
    return (bits ^ (1 << (width - 1))) - (1 << (width - 1))

def branch_target(word, at):
    if word & 0x7c00_0000 == 0x1400_0000:
        return at + signed(word, 0, 26) * 4
    if word & 0xff00_0010 == 0x5400_0000 or word & 0x7e00_0000 == 0x3400_0000:
        return at + signed(word, 5, 19) * 4
    if word & 0x7e00_0000 == 0x3600_0000:
        return at + signed(word, 5, 14) * 4
    return None

targets = set(symbols.values())
for at in range(start, start + size, 4):
    pc = at - start + base
    if pc not in relocated:
        target = branch_target(unpack_from("<I", original, at)[0], pc)
        if target is not None:
            targets.add(target)

changes = []
for symbol, sites in (
    ("_mech_compact_numeric_66683_vector", (0x45c, 0xbb4)),
):
    beginning = symbols[symbol]
    for site in sites:
        pc = beginning + site
        assert pc not in set(symbols.values()) | relocated and pc - 4 not in relocated
        # The false short-circuit edge loads zero before jumping to TBNZ.
        # Send that exact edge directly to the original false successor.
        predecessors = [
            address - start + base for address in range(start, start + size, 4)
            if address - start + base not in relocated and
            branch_target(unpack_from("<I", original, address)[0], address - start + base) == pc
        ]
        jump, = predecessors
        assert jump == pc - 32 and jump not in targets | relocated and jump - 4 not in relocated
        skip = start + jump - base
        zero, incoming = unpack_from("<II", original, skip - 4)
        assert zero == 0xd280_000f and incoming & 0xfc00_0000 == 0x1400_0000
        displacement = (pc + 4 - jump) // 4
        replacement = 0x1400_0000 | (displacement & 0x3ff_ffff)
        assert branch_target(replacement, jump) == pc + 4
        pack_into("<I", candidate, skip, replacement)
        changes.append(dict(symbol=symbol, offset=jump-beginning, target=site+4,
                            before=hex(incoming), after=hex(replacement)))
        file_offset = start + pc - base
        cset, branch = unpack_from("<II", original, file_offset - 4)
        assert cset & 0x7fff_ffe0 == 0x1a9f_17e0, (symbol, site, hex(cset))
        assert branch & 0xfff8_0000 == 0x3700_0000 and cset & 31 == branch & 31
        displacement = signed(branch, 5, 14)
        target = pc + displacement * 4
        assert target in targets
        replacement = 0x5400_0000 | ((displacement & 0x7ffff) << 5)
        # The bit branch observes the 0/1 result of the immediately preceding
        # CSET EQ. B.EQ observes the same flags and preserves the result register.
        assert branch_target(replacement, pc) == target
        pack_into("<I", candidate, file_offset, replacement)
        changes.append(dict(symbol=symbol, offset=site, target=target - beginning,
                            cset=hex(cset), before=hex(branch), after=hex(replacement)))
assert len(candidate) == len(original)
output.write_bytes(candidate)
note.write_text(json.dumps(dict(original_sha256=sha256(original).hexdigest(),
                                candidate_sha256=sha256(candidate).hexdigest(),
                                changes=changes), indent=2) + "\n")
