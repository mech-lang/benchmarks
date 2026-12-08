"""Measure diagnostic checksums and full encodes with the same fixture schedule."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from statistics import geometric_mean
from subprocess import check_output
import json
import runpy


SUITE=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
FIXTURES=('prefix-natural-4096','prefix-natural-8192','prefix-natural-32768','prefix-natural-1048576')
PARTIALS=('stage-parse','stage-codebook')


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('--encoder', default='medium-tight')
    cli.add_argument('--partials', nargs='+', default=PARTIALS)
    cli.add_argument('--focus', nargs='+', default=FIXTURES)
    cli.add_argument('--output', default='encoder-boundaries.json')
    args=cli.parse_args()
    here=Path(__file__).resolve().parent
    scratch=here.parent
    harness=runpy.run_path(str(scratch.parent/'benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/fixture-parity/measure.py'))
    data=json.loads(SUITE.read_bytes())
    original={'libdeflate':scratch/'libdeflate','encoder':here/args.encoder/'worker'}
    selected=[(i, case) for i, case in enumerate(data) if case['name'] in args.focus]
    assert len(selected)==len(args.focus)
    outcome={}
    for name in args.partials:
        diagnostic=here/name/'worker'
        workers={**original,'diagnostic':diagnostic}
        checked={}
        blocks={}
        for _,case in selected:
            key=case['name']
            entry=checked[key]=harness['verify'](case,original)
            prefix=Path(case['prefix']).read_bytes()
            meter=check_output([diagnostic,*harness['fixture_args'](case),'--verify'])
            assert meter.startswith(prefix) and len(meter)>len(prefix)
            checksum=meter[len(prefix):]
            entry['diagnostic']={'bytes':len(checksum),'sha256':sha256(checksum).hexdigest()}
            blocks[key] = {}
        with (here/f'{name}-measurement.log').open('w') as log:
            for direction, order in (('forward', selected), ('reverse', reversed(selected))):
                for index,case in order:
                    key=case['name']
                    blocks[key][direction]=harness['measure'](index,case,workers,checked[key],direction,3)
                    print(key,direction,blocks[key][direction]['median_ns_per_call'],file=log)
        for key in checked:
            ratios=tuple(blocks[key][d]['paired_time_over_libdeflate'] for d in ('forward','reverse'))
            median=[blocks[key][d]['median_ns_per_call'] for d in ('forward','reverse')]
            print(name,key,geometric_mean(row['diagnostic']/row['encoder'] for row in ratios),median,flush=True)
        outcome[name]={'workers':{label:sha256(p.read_bytes()).hexdigest() for label,p in workers.items()},
                       'verified_payloads':checked,'timings':blocks}
    (here/args.output).write_text(json.dumps(outcome,indent=2)+'\n')


if __name__=='__main__':
    main()
