"""Exercise the new timer on separately generated, prefixed inputs before qualification."""
from pathlib import Path
import struct
import sys
from support import blob, read, sha, same, write
from references import HIST
from campaign_stats import balanced_cycles
from .build import binding
from .collect import collect_case
from .protocol import ACTORS, case_spec
from .verify import replay


def pilot(dest,package,out):
    build = binding(dest,package)
    out.mkdir()
    write(out/'workers.json',build)
    for index,n in enumerate((2,4,6)):
        path = out/str(n)
        path.mkdir()
        data,prefix = bytes.fromhex('5725378899ff')[:n],b'phase'
        body = b'\x01'+struct.pack('<HH',n,65535-n)+data
        case = dict(name='pilot-'+str(n),capacity=len(prefix)+len(body),raw_bytes=len(body),
                    input_bytes=n,prefix_bytes=len(prefix))
        for k,v in dict(input=data,prefix=prefix,expected=prefix+body).items():
            (path/k).write_bytes(v)
            case[k] = str(path/k)
            case[k+'_sha256'] = sha(path/k)
        oracle = dict(output_sha256=blob(body),capacity=case['capacity'],raw_bytes=len(body),
                      matches_reference_bytes=True)
        roles = ('archive','F') if index%2 else ('F','archive')
        spec = case_spec(dest,case,oracle,ACTORS,dict(zip(ACTORS,(*roles,'roc','libdeflate'))),build['workers'])
        collect_case(path/'case',spec,ACTORS,index)
        blocks = replay(path/'case',spec,ACTORS,index,balanced_cycles)
        print(n, len(blocks)*spec['count']*4, 'verified timed calls', flush=True)
    same(binding(dest,package),build,'pilot binaries')


if __name__ == '__main__':
    pilot(*(Path(p).resolve() for p in sys.argv[1:]))
