"""Check all independently decoded Level 6 streams and keep every size result."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('inventory',type=Path)
    cli.add_argument('harness',type=Path)
    cli.add_argument('baseline',type=Path)
    cli.add_argument('candidate',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    verify=runpy.run_path(str(args.harness))['verify']
    actors={'libdeflate':Path('libdeflate').resolve(),'incumbent':args.baseline.resolve(),'candidate':args.candidate.resolve()}
    reports={}
    for case in json.loads(args.inventory.read_bytes()):
        reports[case['name']]=verify(case,actors)
    pass_size=[case for case,row in reports.items() if row['candidate']==row['libdeflate']
               or row['candidate']['bytes']<row['libdeflate']['bytes']]
    oversize={case:row for case,row in reports.items() if case not in pass_size}
    report={'actors':{name:sha256(binary.read_bytes()).hexdigest() for name,binary in actors.items()},
            'checks':reports,'passing':pass_size,'size_losses':oversize}
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(len(reports),'independently decoded;',len(pass_size),'size passes',flush=True)
    for case,row in oversize.items():
        print('size loss',case,row['candidate']['bytes'],row['libdeflate']['bytes'],flush=True)
    for case in ('prefix-natural-32768','prefix-natural-65536','prefix-natural-1048576','heldout-slides-65537'):
        print(case,reports[case]['candidate']['bytes'],reports[case]['libdeflate']['bytes'],flush=True)


if __name__=='__main__':
    main()
