from hashlib import sha256
from pathlib import Path
import json
import re
import struct
import subprocess
import sys

original, dest = map(Path, sys.argv[1:3])
dest.mkdir()
baseline = original.read_bytes()
assert sha256(baseline).hexdigest() == "34f0fc2a76a8e92e63e7dec44d2dc63b4f988357eb8b8145c4acff6ea7f33ebb"
disassembly = subprocess.check_output(["otool","-tV",original], text=True)
begin = disassembly.index("_mech_compact_numeric_475_vector:")
end = disassembly.index("_mech_compact_numeric_3009_no_growth_composed:")
instructions = {}
for line in disassembly[begin:end].splitlines():
    if m := re.match(r"^([0-9a-f]{16})\t(.*)$",line):
        instructions[int(m[1],16)] = m[2].split(" ;",1)[0]

all_instructions = {}
for line in disassembly.splitlines():
    if m := re.match(r"^([0-9a-f]{16})\t(.*)$",line):
        all_instructions[int(m[1],16)] = m[2].split(" ;",1)[0]

# The baseline matcher has no indirect entry or jump to a local instruction.
# Check every direct transfer to the edited ranges, including the cold entries
# whose original comparison and selection move to existing padding.
assert not any(re.match(r"br(?:a[ab])?\t",i) for i in instructions.values())
symbols = subprocess.check_output(["nm","-n",original],text=True)
relocations = subprocess.check_output(["otool","-rv",original],text=True)
def incoming(target):
    return {addr for addr,i in all_instructions.items()
            if re.match(r"(?:b(?:l|\.[a-z]+)?|[ct]b(?:z|nz))\t",i)
            and re.search(rf"\b0x{target:x}$",i)}

patch = {}
def branch(source,target):
    delta=target-source
    assert delta % 4==0 and -(1<<27)<=delta<(1<<27)
    return 0x14000000 | ((delta//4) & ((1<<26)-1))

def read(data,addr):
    return struct.unpack_from("<I",data,text+addr)[0]

def write(addr,insn):
    assert addr not in patch and addr in instructions
    assert not re.search(rf"^{addr:016x}\s", symbols,re.M)
    assert not re.search(rf"^{addr:08x}\s", relocations,re.M)
    patch[addr]=insn

header=32
text=None
for _ in range(struct.unpack_from("<I",baseline,16)[0]):
    command,size=struct.unpack_from("<II",baseline,header)
    if command==0x19:
        for i in range(struct.unpack_from("<I",baseline,header+64)[0]):
            section=header+72+80*i
            if baseline[section:section+16].rstrip(b"\0")==b"__text":
                address=struct.unpack_from("<Q",baseline,section+32)[0]
                assert address==0 and text is None
                text=struct.unpack_from("<I",baseline,section+48)[0]
    header+=size
assert text is not None

# The EQ branch and the move to x22 leave the x24/x3 flags intact.
assert instructions[0x320] == instructions[0x32c] == "cmp\tx24, x3"
assert instructions[0x324] == "b.eq\t0x45c" and instructions[0x328] == "fmov\tx22, d2"
assert read(baseline,0x320)==read(baseline,0x32c)
assert instructions[0x330] == "b.hs\t0x444"
assert not incoming(0x324) and not incoming(0x328) and not incoming(0x330)
assert incoming(0x32c)=={0x510,0x1084}
write(0x32c,0xd503201f)
write(0x1478,read(baseline,0x320))
write(0x147c,branch(0x147c,0x330))
for edge in incoming(0x32c):write(edge,branch(edge,0x1478))

# On the fallthrough from the LO branch the condition for CSEL is
# already true. Other entries perform the original compare and select.
assert instructions[0x6a8] == instructions[0x6b0] == "cmp\tx19, x14"
assert instructions[0x6ac] == "b.lo\t0x8f0"
assert instructions[0x6b4] == "csel\tx1, x4, xzr, hs"
assert not incoming(0x6ac) and not incoming(0x6b4)
assert incoming(0x6b0)=={0x90c,0xb6c,0xe70}
write(0x6b0,0xaa0403e1)   # mov x1, x4
write(0x6b4,0xd503201f)   # nop
write(0x146c,read(baseline,0x6b0))
write(0x1470,read(baseline,0x6b4))
write(0x1474,branch(0x1474,0x6b8))
for edge in incoming(0x6b0):write(edge,branch(edge,0x146c))
assert instructions[0x140c] == "b\t0x10d0"
assert all(read(baseline,n)==0 and not incoming(n) for n in range(0x146c,0x1480,4))

object=bytearray(baseline)
receipt={}
for addr,new in sorted(patch.items()):
    receipt[f"{addr:#x}"]={"instruction":instructions[addr],"before":f"{read(baseline,addr):08x}","after":f"{new:08x}"}
    struct.pack_into("<I",object,text+addr,new)
(dest/"diagnostic.o").write_bytes(object)
(dest/"identity.json").write_text(json.dumps({"archive_object_sha256":sha256(baseline).hexdigest(),
    "candidate_sha256":sha256(object).hexdigest(),"edits":receipt},indent=2)+"\n")
