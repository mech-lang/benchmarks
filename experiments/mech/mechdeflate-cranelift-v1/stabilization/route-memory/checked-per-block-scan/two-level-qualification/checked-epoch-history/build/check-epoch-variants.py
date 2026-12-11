"""Test optional history recognition on disjoint temporary inputs."""
import concurrent.futures as futures
import json,sys,hashlib,subprocess,shlex
from pathlib import Path
t=Path(sys.argv[1])
args=shlex.split((t/'level6.command').read_text())
source=Path(args[2])
orig=source.read_text()
patches={
    'seed-slot': ('  heads[65537u64] = first','  heads[65538u64] = first'),
    'short-key': ('  triple := bt-narrow32(bits/and(key, 16777215u64))','  triple := bt-narrow32(bits/and(key, 16777214u64))'),
    'epoch-map': ('false => wide - 32768u64).','false => wide - 32767u64).'),
    'short-link': ('distances[level6-window-slot3(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous3))','distances[level6-window-slot3(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous4))'),
    'packed-key': ('b := level6-window-index-key(a.heads, a.links, bits/wrapping-add(position, 1u64), bits/shift-right-wrap(word, 8u64))','b := level6-window-index-key(a.heads, a.links, bits/wrapping-add(position, 1u64), bits/shift-right-wrap(word, 9u64))'),
}
def check(name):
    dest=t/'negative'/name
    dest.mkdir(parents=True)
    modified=dest/source.name
    before,after=patches[name]
    assert orig.count(before)==1
    modified.write_text(orig.replace(before,after))
    cmd=args.copy()
    cmd[2]=str(modified)
    cmd[-2]=str(dest)
    (dest/'command').write_text(shlex.join(cmd)+'\n')
    with (dest/'build.log').open('wb') as out:
        run=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT)
    report=json.loads((dest/'report.json').read_bytes())
    table=report['checked_admission_inventory']['nested_byte_tables']
    rows=table['writer_action_coverage']['sliding_history']
    assert len(rows)==1,rows
    row,=rows.values()
    assert 'Ok' in row and len(row['Ok']['fills'])==3,row
    assert not table.get('epoch_histories')
    if run.returncode==0: assert table["epoch_histories"] == {} and table["whole_entry"]["selected_code"]=="established"
    result=dict(exit_code=run.returncode,whole_entry=table.get('whole_entry'),history=row,
        source_sha256=hashlib.sha256(modified.read_bytes()).hexdigest(),emitted=(dest/'diagnostic.o').exists())
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(name,run.returncode,'epoch evidence absent, original serial history certified',flush=True)
    return result
if __name__=='__main__':
    names=sys.argv[2:] or list(patches)
    for name in names:assert orig.count(patches[name][0])==1,(name,orig.count(patches[name][0]))
    with futures.ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(check,names))
