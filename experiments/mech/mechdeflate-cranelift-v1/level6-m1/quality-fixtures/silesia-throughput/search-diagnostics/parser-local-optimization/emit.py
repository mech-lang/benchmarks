"""Compare local CFG cleanup in the separately compiled parser."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copy2
from subprocess import STDOUT, run


CLEANUP = ('MECH_COMPACT_PHASE_LOCAL_CLEANUP', 'MECH_COMPACT_PHASE_THREAD_STATE_DISPATCH')
MODES = {
    'control': (),
    'local-cleanup': CLEANUP,
    'defaulted-loads': (*CLEANUP, 'MECH_COMPACT_SELECT_DEFAULTED_LOADS'),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=tuple(MODES))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    matched = root/'scan-region-layout/parser'
    freeze = json.loads((stage/'starting-qualification.json').read_text())
    assert digest(matched/'fragment.mec') == digest(Path(freeze['source']))
    out = stage/args.mode
    out.mkdir()
    profile = (matched/'compiler.mcfg').read_text()
    old_report = matched/'capture-report'
    assert profile.count(str(old_report))==1
    profile = profile.replace(str(old_report), str(out/'capture-report'))
    anchor = '  legacy: [\n'
    assert profile.count(anchor)==1
    flags = ''.join(f'    {{ name: "{flag}" value: "1" }}\n' for flag in MODES[args.mode])
    profile = profile.replace(anchor, anchor + flags)
    (out/'compiler.mcfg').write_text(profile)
    (out/'program.mecb').symlink_to(matched/'program.mecb')
    copy2(matched/'fragment.mec',out/'fragment.mec')
    driver = root/'phase-loop-cleanup/emit-phase-loop'
    settings = re.findall(r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}',profile)
    assert len(settings)==profile.count('{ name:')
    with (out/'emit.log').open('w') as log:
        command = [driver,out/'program.mecb',out/'native',*(f'{n}={v}' for n,v in settings)]
        run(command,cwd=lab,stdout=log,stderr=STDOUT,check=True)
    native = out/'native/program.o'
    if args.mode=='control':
        assert digest(native)==digest(matched/'native/program.o')
        print('the alternate driver reproduced the parser object',flush=True)
        return
    report = json.loads((out/'native/metadata.json').read_text()).get('checked_phase_regions')
    assert report
    lines = (out/'emit.log').read_text().splitlines()
    for line in lines:
        if 'local dispatch:' in line or 'local CFG:' in line or 'defaulted loads folded:' in line:
            print(args.mode,line,flush=True)
    (out/'regions.json').write_text(json.dumps(report,indent=2)+'\n')
    if digest(native)==digest(matched/'native/program.o'):
        print(args.mode,'identical parser object',flush=True)
        return
    suite = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = suite/'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    with (out/'link.log').open('w') as log:
        run(['/usr/bin/clang','-arch','arm64','-mmacosx-version-min=15.0','-Wl,-dead_strip',
             lab/'fixture-host.o',lab/'fixture-mech.a',native,allocator,'-o',out/'worker'],
            cwd=lab,stdout=log,stderr=STDOUT,check=True)
    expected = dict(
        source=out/'fragment.mec',source_control=Path(freeze['source']),driver=driver,
        settings=out/'compiler.mcfg',canonical=out/'program.mecb',
        program=native,worker=out/'worker',control=Path(freeze['worker']),
    )
    (out/'build-pins.json').write_text(json.dumps({k:digest(p) for k,p in expected.items()},indent=2)+'\n')
    print(args.mode,report,flush=True)


if __name__=='__main__':
    main()
