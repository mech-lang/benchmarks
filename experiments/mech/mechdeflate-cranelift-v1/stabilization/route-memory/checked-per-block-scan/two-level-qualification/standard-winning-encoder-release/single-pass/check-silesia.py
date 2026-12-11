import hashlib,json,sys,subprocess,zlib,os
from pathlib import Path
root,ref,timed,dest=map(Path,sys.argv[1:])
d=json.loads(timed.read_text())
pin=json.loads((ref/'level12-reference.json').read_text())['silesia_independent_inflation']
inputs=json.loads((root/'level12-smoke/inputs.json').read_text())
def sha(b):
    return hashlib.sha256(b).hexdigest()
assert sha(Path(d['archive']['path']).read_bytes())==d['archive']['sha256']
out={}
for name,row in d['rows'].items():
    path=ref/'silesia'/name
    original=path.read_bytes()
    assert sha(original)==inputs['silesia_inputs'][name]['sha256']
    hashes={}
    for k,a in d['actors'].items():
        assert sha(Path(a['path']).read_bytes())==a['sha256']
        env=os.environ.copy()
        if k=='archive': env['MECHDEFLATE_LEVEL']='12'
        raw=subprocess.check_output([a['path'],path,'--verify'],env=env)
        z=zlib.decompressobj(-15)
        assert z.decompress(raw)+z.flush()==original and z.eof and not z.unused_data and not z.unconsumed_tail
        check={'bytes':len(raw),'sha256':sha(raw)}
        assert check==pin[name]['F' if k=='archive' else k] and len(raw)==row[k]['bytes']
        hashes[k]=check
    out[name]={'outputs':hashes,'same':hashes['archive']==hashes['libdeflate'],'independent_inflation':True}
    dest.write_text(json.dumps(out,indent=2)+'\n')
    print(name,out[name]['same'],flush=True)
