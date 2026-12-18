"""Negative tests operate on extracted records, outside the archive digest check."""
import sys, tempfile, shutil, gzip, json
from pathlib import Path
from original import scores, PIN, HERE, same, need, table, canonical

def run(root):
    refs=table(HERE.parent/'records/published.csv',PIN)
    historical=scores(root,refs,True)
    with tempfile.TemporaryDirectory() as td:
        out=Path(td)
        for level in [6,12]:
            def unpack(name,dest):
                with gzip.open(root/('level%d-'%level+name+'.gz')) as f:dest.write_bytes(f.read())
            unpack('direct.json',out/f'direct-{level}.json')
            d=out/f'warmed-{level}'
            d.mkdir()
            if level==6:unpack('batched-verified.json',d/'verified.json')
            for side in ('forward','reverse'):
                name=side+('.json' if level==6 else '.jsonl')
                unpack('batched-'+name,d/name)
        same(scores(out,refs,False),historical,'archived public replay')
        def negative(name,change):
            path=out/name
            original=path.read_bytes()
            lines=original.splitlines(keepends=True) if name.endswith('.jsonl') else [original]
            row=json.loads(lines[0])
            change(row)
            path.write_bytes(json.dumps(row).encode()+b'\n'+b''.join(lines[1:]))
            try:scores(out,refs,False)
            except (ValueError,KeyError):pass
            else:raise RuntimeError('accepted '+name)
            finally:path.write_bytes(original)
        negative('direct-6.json',lambda d:d['suites']['fixtures']['rows']['empty']['mech'].update(sha256='a'*64))
        negative('direct-12.json',lambda d:d['suites']['silesia']['rows'].popitem())
        negative('warmed-6/forward.json',lambda d:d['empty']['blocks'][0]['ns'].update(candidate=0))
        negative('warmed-6/reverse.json',lambda d:next(iter(d.values()))['blocks'].reverse())
        negative('warmed-12/forward.jsonl',lambda d:d['blocks'][0]['observations']['candidate'].pop())
        negative('warmed-12/reverse.jsonl',lambda d:d['ratio'].update(candidate=.0001))
        print('Published archive verified. Six mutations rejected.')
if __name__=='__main__':run(Path(sys.argv[1]))
