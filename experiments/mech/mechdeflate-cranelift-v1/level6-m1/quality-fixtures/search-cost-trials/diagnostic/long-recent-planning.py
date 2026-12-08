"""Measure modeled sizes for a one-pass recent-candidate parse on long text."""

from itertools import product
from pathlib import Path
import json
import runpy


MODELS=Path('quality-round/diagnostic')
SPECIFICATIONS=(((3,1),(5,2),(8,1)),((3,1),(5,3),(8,1)),((3,1),(5,4),(8,1)),
                ((4,4),(8,1)),((4,8),(8,1)),((4,2),(5,2),(8,1)),((4,2),(6,1),(9,1)))
POLICIES=((2,6,9,2,3),(3,6,9,2,3),(3,6,7,2,3),(3,5,7,2,4),
          (3,5,9,2,4),(3,6,9,4,3),(3,5,9,4,4))
WANTED=('prefix-natural-16384','prefix-natural-32768','heldout-slides-65537','prefix-natural-65536')


def main():
    inventory=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    reference=json.loads(Path('quality-round/medium-tight/full/verified.json').read_bytes())
    cases=json.loads(inventory.read_bytes())
    matches=runpy.run_path(str(MODELS/'medium-recent-heads.py'))['matches']
    local=runpy.run_path(str(MODELS/'medium-backward-extend.py'))
    huffman=runpy.run_path(str(MODELS/'short-encoding-cost.py'))
    payload=runpy.run_path(str(MODELS/'reverse-parse-cost.py'))['payload']
    results={}
    for case in cases:
        name=case['name']
        if name not in WANTED:
            continue
        length=reference[name]['libdeflate']['bytes']
        data=Path(case['input']).read_bytes()
        trials=[]
        for settings,bits in product(SPECIFICATIONS,(14,15,16)):
            options=matches(data,settings,bits)
            for back in (0,2):
                expanded=local['extend'](options,data,back)
                for depth,literal,fixed,penalty,minimum in POLICIES:
                    tokens,visits=local['choose'](expanded,depth,'price',literal,fixed,penalty,minimum,huffman)
                    modeled=payload(data,tokens,32768,huffman['encode_cost'])
                    trials.append({'settings':settings,'bits':bits,'reclaim':back,'depth':depth,'literal':literal,
                                   'fixed':fixed,'penalty':penalty,'minimum':minimum,'bytes':modeled,
                                   'probes':visits,'matches':len(tokens)})
        trials.sort(key=lambda r:(r['bytes'],r['probes']))
        winners=[r for r in trials if r['bytes']<length]
        fastest=sorted(winners,key=lambda r:(r['probes'],r['bytes']))
        print(name,length,'passing',len(winners),'smallest',trials[0],'fewest probed positions',fastest[:1],flush=True)
        results[name]={'reference_bytes':length,'trials':trials}
    (MODELS/'long-recent-planning.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    main()
