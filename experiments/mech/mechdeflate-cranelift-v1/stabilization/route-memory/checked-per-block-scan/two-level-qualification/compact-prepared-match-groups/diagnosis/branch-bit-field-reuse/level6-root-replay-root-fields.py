from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re
import struct
import subprocess
import sys

source, output = map(Path, sys.argv[1:])
data = bytearray(source.read_bytes())
assert data[:4] == b'\xcf\xfa\xed\xfe'
assert struct.unpack_from('<I',data,4)[0] == 0x100000c
commands = struct.unpack_from('<I',data,16)[0]
offset = 32
sections = []
for _ in range(commands):
    kind, size = struct.unpack_from('<II',data,offset)
    if kind == 0x19:
        count = struct.unpack_from('<I',data,offset+64)[0]
        for n in range(count):
            section = offset + 72 + n*80
            s,segment,addr,length,start = struct.unpack_from('<16s16sQQI',data,section)
            if s.rstrip(b'\0') == b'__text' and segment.rstrip(b'\0') == b'__TEXT':
                sections.append((addr,length,start))
    offset += size
(base, nbytes, code), = sections
name = '_mech_compact_closed_v2'
listing = subprocess.check_output(['otool','-tv',source],text=True).split(name+':\n',1)[1]
extent = []
for line in listing.splitlines():
    address = re.match('^([a-f0-9]{16})\t',line)
    if not address:
        break
    extent.append(int(address[1],16))
assert extent == list(range(extent[0],extent[-1]+4,4))
begin = extent[0]
limit = extent[-1]+4
assert base <= begin < limit <= base+nbytes

def word(at):
    return struct.unpack_from('<I',data,code+at-base)[0]

def target(at, instruction, shift,bits):
    number = (instruction >> shift) & ((1<<bits)-1)
    return at + (number - ((number>>(bits-1))<<bits))*4

def flow(at):
    instruction = word(at)
    if instruction & 0xfc00_0000 == 0x1400_0000:
        return [target(at,instruction,0,26)]
    if instruction & 0xff00_0010 == 0x5400_0000 or instruction & 0x7e00_0000 == 0x3400_0000:
        return [at+4,target(at,instruction,5,19)]
    if instruction & 0x7e00_0000 == 0x3600_0000:
        return [at+4,target(at,instruction,5,14)]
    if instruction & 0xfc00_0000 == 0x9400_0000:  # Direct call
        branch = target(at,instruction,0,26)
        # A direct call also returns to the following instruction. Include
        # provisional in-function destinations conservatively.
        return [at+4,branch] if begin <= branch < limit else [at+4]
    if instruction & 0xffff_fc1f == 0xd63f_0000:  # Indirect call
        return [at+4]
    if (instruction & 0xffff_fc1f == 0xd65f_0000 or instruction in (0xd65f_0bff,0xd65f_0fff)
        or instruction & 0xffe0_001f == 0xd420_0000 or instruction & 0xffff_0000 == 0):
        return []
    assert instruction & 0xfe00_0000 != 0xd600_0000, (hex(at),hex(instruction))
    assert instruction & 0xff00_0000 != 0x5400_0000, (hex(at),hex(instruction))
    return [at+4]

incoming = Counter({begin: 1})
seen = set()
pending = [begin]
while pending:
    at = pending.pop()
    if at in seen:
        continue
    assert begin <= at < limit, hex(at)
    seen.add(at)
    for successor in flow(at):
        incoming[successor] += 1
        pending.append(successor)

edits = {}
for at in sorted(seen):
    if at+8 >= limit:
        continue
    extract, cmp, branch = (word(at+delta) for delta in (0,4,8))
    if extract & 0xffc0_0000 not in (0x5300_0000,0xd340_0000):
        continue
    dest, src = extract&31, (extract>>5)&31
    if dest in (src,31) or ((extract>>16)&63) > ((extract>>10)&63):
        continue
    if (cmp & 0x7f00_001f != 0x7100_001f and cmp & 0x7f20_001f != 0x6b00_001f) or ((cmp>>5)&31) != dest:
        continue
    if incoming[at+4] != 1 or incoming[at+8] != 1 or branch & 0xff00_0010 != 0x5400_0000:
        continue
    for successor in flow(at+8):
        if successor != at and incoming[successor] == 1 and word(successor) == extract:
            edits[successor] = (at,extract)
assert edits
for at in edits:
    struct.pack_into('<I',data,code+at-base,0xd503201f)
output.write_bytes(data)
receipt = {
    'function': name, 'old_sha256': sha256(source.read_bytes()).hexdigest(),
    'new_sha256': sha256(data).hexdigest(), 'reachable_words': len(seen),
    'changes': [{'reuse_at':f'{original:#x}','remove_at':f'{site:#x}','word':f'{codeword:08x}'}
                for site,(original,codeword) in sorted(edits.items())],
}
(output.parent/'instruction-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(len(edits), 'proven register matches in the Level 6 object')
