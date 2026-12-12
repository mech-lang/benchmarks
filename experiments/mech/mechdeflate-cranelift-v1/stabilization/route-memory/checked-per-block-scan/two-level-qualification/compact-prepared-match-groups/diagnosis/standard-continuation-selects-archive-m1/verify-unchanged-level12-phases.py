from hashlib import sha256
from pathlib import Path
import json
import re
import struct
import subprocess
import sys


def phases(path, symbols):
    listing = subprocess.check_output(['otool', '-tvV', path], text=True)
    contents = path.read_bytes()
    assert struct.unpack_from('<I', contents)[0] == 0xfeedfacf, path
    load_commands = struct.unpack_from('<I', contents, 16)[0]
    section = None
    command = 32
    for _ in range(load_commands):
        kind, size = struct.unpack_from('<2I', contents, command)
        if kind == 0x19:
            count = struct.unpack_from('<I', contents, command + 64)[0]
            for i in range(count):
                fields = struct.unpack_from('<16s16sQQI', contents, command + 72 + i * 80)
                name, segment, address, length, offset = fields
                if name.rstrip(b'\0') == b'__text' and segment.rstrip(b'\0') == b'__TEXT':
                    section = address, length, offset
        command += size
    assert section is not None, path
    address, length, offset = section
    result = {}
    for symbol in symbols:
        body = listing.split(f'_{symbol}:\n',1)[1]
        body = re.split(r'(?m)^\S.*:\n',body,maxsplit=1)[0]
        addresses = [int(line.split()[0],16) for line in body.splitlines() if re.match(r'^[0-9a-f]{16}\s',line)]
        start,end=addresses[0],addresses[-1]+4
        assert address <= start < end <= address+length
        result[symbol]=contents[offset+start-address:offset+end-address]
    return result


prior, candidate, out = map(Path, sys.argv[1:])
symbols = ('mech_compact_numeric_488_vector', 'mech_compact_numeric_3022_no_growth_composed')
base, next_ = (phases(file, symbols) for file in (prior,candidate))
assert base == next_, 'A retained Level 12 phase changed'
proof = {'previous':sha256(prior.read_bytes()).hexdigest(), 'candidate':sha256(candidate.read_bytes()).hexdigest(),
         'phases':{name:{'bytes':len(code),'sha256':sha256(code).hexdigest()} for name,code in base.items()}}
out.write_text(json.dumps(proof,indent=2)+'\n')
