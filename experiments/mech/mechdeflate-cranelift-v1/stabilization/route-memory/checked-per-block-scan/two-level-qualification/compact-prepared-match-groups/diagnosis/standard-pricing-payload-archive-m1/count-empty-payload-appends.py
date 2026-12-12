from pathlib import Path
import json
import sys
import zlib

decoder, inventory, output = map(Path, sys.argv[1:4])
functions={}
script=decoder.read_text().split('\nmanifest, out = ',1)[0]
exec(script,functions)
Bits=functions['Bits']
code=functions['code']
targets={'16384-distribution-change','reymont-prefix-1024','prefix-natural-1024','prefix-random-4096','prefix-repeated-1024'}
records=[]
for fixture in json.loads(inventory.read_text()):
    if fixture['name'] not in targets:
        continue
    source=Path(fixture['input']).read_bytes()
    raw=Path(fixture['expected']).read_bytes()[fixture['prefix_bytes']:]
    assert zlib.decompress(raw,-15)==source
    bits=Bits(raw)
    blocks=[]
    final=False
    while not final:
        final,kind=bits.read(1),bits.read(2)
        if kind==0:
            bits.at=(bits.at+7)&~7
            length=bits.read(16)
            assert bits.read(16)==65535-length
            bits.at+=8*length
            continue
        literals,distances=(functions['read_tree'](bits) if kind==2 else
            (functions['fixed_litlen'],functions['fixed_dist']))
        # The selected path emitter flushes once per token. A framing EOB
        # contributes to the block flush and does not enter the payload loop.
        tokens,flushes,empty,literal_tokens=0,0,0,0
        while True:
            begin=bits.at
            sym=code(bits,literals)
            if sym==256:
                break
            if sym>256:
                bits.read(functions['length_extra'][sym-257])
                distance=code(bits,distances)
                bits.read(functions['distance_extra'][distance])
            else:
                literal_tokens+=1
            written=(bits.at//8)-(begin//8)
            tokens+=1
            flushes+=written>0
            empty+=written==0
        blocks.append({'kind':kind,'tokens':tokens,'literals':literal_tokens,
                       'zero_byte_token_flushes':empty,'nonempty_token_flushes':flushes})
    records.append({'case':fixture['name'],'blocks':blocks})
output.write_text(json.dumps(records,indent=2)+'\n')
