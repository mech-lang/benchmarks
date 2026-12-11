
from pathlib import Path
import json,os,shlex,subprocess,sys

s=Path(__file__).parent
trial=s/'scoped-history-probe'
prior=s/'byte-work/package'
for level, expected_loan in [(6,0),(12,None)]:
    leveldir=trial/f'level{level}'
    decoded=leveldir/'decoded'
    decoded.mkdir()
    args=shlex.split((trial/f'level{level}.command').read_text())
    args[-2:] = [str(decoded),'bytecode']
    (decoded/'command').write_text(shlex.join(args)+'\n')
    with (decoded/'log').open('wb') as log:
        p=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
    if p.returncode:
        print((decoded/'log').read_text()[-1600:],flush=True)
        sys.exit(p.returncode)
    assert (leveldir/'diagnostic.o').read_bytes() == (decoded/'diagnostic.o').read_bytes()
    assert (leveldir/'program.mbc').read_bytes() == (decoded/'program.mbc').read_bytes()
    def checked(path):
        d=json.loads(path.read_bytes())
        return [d['checked_admission_inventory'],d['object_attempts'][0]['checked_resources']]
    a,b=[checked(path/'report.json') for path in [leveldir,decoded]]
    assert a==b
    launch=a[1].get('sliding_history')
    if expected_loan is None:
        assert launch is None
        assert (leveldir/'diagnostic.o').read_bytes() == (prior/'build/program.o').read_bytes()
    else:
        assert launch is not None and launch['input_port']==expected_loan
    print('source and decoded', level, launch, a[1]['production_selected']['stack'],flush=True)
