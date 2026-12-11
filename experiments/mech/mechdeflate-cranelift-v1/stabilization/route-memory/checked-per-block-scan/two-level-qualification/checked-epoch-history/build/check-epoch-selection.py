"""Confirm the extra source evidence and exact code identity on an ordinary build."""
from pathlib import Path
import json,sys,hashlib,gzip
def read(root):
    p=root/'report.json'
    return json.loads(p.read_bytes() if p.is_file() else gzip.decompress((root/'report.json.gz').read_bytes()))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(root,base):
    before=read(base); after=read(root)
    table=after['checked_admission_inventory']['nested_byte_tables']
    assert table['whole_entry']['selected_code']=='established'
    proof=table.pop('epoch_histories')
    assert len(proof)==1
    for scope,epoch in proof.items():
        history=table['writer_action_coverage']['sliding_history'][scope]['Ok']
        assert epoch['port']==history['port'] and len(set(epoch['seed_writes']))==2
        assert set(epoch['fills'])=={str(k) for k in history['fills']} and len(epoch['fills'])==3
        sites=[]
        for k,fill in epoch['fills'].items():
            f=table['writer_resources']['history_fills'][k]
            assert (f['width'],f['reserve'],f['port'])==(16384,4,fill['port'])
            assert f['port']==epoch['port'] and fill['header']==f['scopes'][1]['header']
            assert len(fill['grouped'])==4
            for ins in [*fill['grouped'],fill['single']]:
                a,b,c=[ins[key] for key in ('head_reads','head_writes','link_writes')]
                assert len(a)==len(b)==len(c)==2
                assert max(a)<min(b)
                sites+=a+b+c
        assert len(set(sites))==len(sites)==90
    assert after['checked_admission_inventory']==before['checked_admission_inventory']
    assert after['object_attempts'][-1]['checked_resources']==before['object_attempts'][-1]['checked_resources']
    assert after['source_revision']==before['source_revision']
    expected=json.loads((base/'results.json').read_bytes()) if (base/'results.json').is_file() else json.loads((base/'decoded/results.json').read_bytes())
    if (root/'diagnostic.o').exists():
        assert digest(root/'diagnostic.o')==expected['source_and_decoded_object_sha256']
        assert digest(root/'program.mbc')==expected['bytecode_sha256']
    return proof
if __name__=='__main__':
    src,base,out=map(Path,sys.argv[1:])
    proof=verify(src,base)
    assert verify(src/'decoded',base)==proof
    out.write_text(json.dumps(proof,indent=2)+'\n')
    print('Both forms verified the same three fills, 15 insertions and 90 head/link operations with unchanged selected resources.')
