"""Check stream identity at the boundary of the sliding match window."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory


def main():
    parser=ArgumentParser(__doc__)
    parser.add_argument('harness',type=Path)
    parser.add_argument('baseline',type=Path)
    parser.add_argument('candidate',type=Path)
    parser.add_argument('report',type=Path)
    parser.add_argument('--allow-different', action='store_true')
    args=parser.parse_args()
    actors={name:getattr(args,name).resolve() for name in ('baseline','candidate')}
    workbook=runpy.run_path(str(Path(__file__).with_name('verify-medium-workers.py')))
    verify=runpy.run_path(str(args.harness))['verify']
    lengths=(10000,10001,16383,16384,32764,32765,32767,32768,32769,32770,33027,
             65532,65535,65536,65537,65538,98304,98305,131073)
    rows={}
    with TemporaryDirectory() as temp:
        directory=Path(temp)
        data=directory/'data'
        prefix=directory/'prefix'
        for length in lengths:
            for seed in (0,4,7):
                name=f'{length}-{seed}'
                raw=workbook['generate'](length,seed)
                content=b'preset prefix' if seed else b''
                data.write_bytes(raw)
                prefix.write_bytes(content)
                identity=sha256(raw).hexdigest()
                result=verify({
                    'name':name,'input':str(data),'prefix':str(prefix),
                    'input_bytes':length,'input_sha256':identity,
                    'prefix_bytes':len(content),'capacity':len(content)+(16 if seed else 0),
                },actors)
                if args.allow_different:
                    rows[name] = {'input_sha256': identity, 'streams': result}
                else:
                    assert result['baseline']==result['candidate'], (name,result)
                    rows[name]={'input_sha256':identity,'stream':result['candidate']}
    args.report.write_text(json.dumps({
        'workers':{name:sha256(path.read_bytes()).hexdigest() for name,path in actors.items()},
        'checked':rows,
    },indent=2)+'\n')
    if args.allow_different:
        changed = sum(row['streams']['baseline'] != row['streams']['candidate'] for row in rows.values())
        print(len(rows), 'sliding-window streams decoded with', changed, 'different valid streams.', flush=True)
    else:
        print(len(rows),'generated streams crossed the dispatch and history boundaries with exact output',flush=True)


if __name__=='__main__':
    main()
