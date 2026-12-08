"""Compile an independently allocated checked scan region."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2
from subprocess import STDOUT, run


MODES = {
    'parser': (198075, 271814),
    'block': (24993, 245805),
    'match-scan': (25706, 226901),
    'seek': (25726, 209632),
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
    freeze = json.loads((stage/'starting-qualification.json').read_text())
    artifact = Path(freeze['artifact'])
    weights = json.loads((stage/'region-candidates.json').read_text())
    start, exit_node = MODES[args.mode]
    assert any(r['entry']==start and r['normal_exit']==exit_node for r in weights['possible_regions'])
    config = Path(freeze['unweighted_compiler_settings']).read_text()
    out = stage/args.mode
    out.mkdir()
    settings = f'''    {{ name: "MECH_COMPACT_CHECKED_PHASE_WINDOWS" value: "{start}:{exit_node}:-" }}
    {{ name: "MECH_COMPACT_REGION_REGISTER_INPUTS" value: "1" }}
    {{ name: "MECH_COMPACT_PHASE_CAPTURE_REPORT" value: "{out / 'capture-report'}" }}
'''
    anchor = '  legacy: [\n'
    assert config.count(anchor)==1
    (out/'compiler.mcfg').write_text(config.replace(anchor,anchor+settings))
    (out/'program.mecb').symlink_to(artifact/'program.mecb')
    copy2(freeze['source'],out/'fragment.mec')
    driver = Path(freeze['compiler_driver'])
    with (out/'emit.log').open('w') as log:
        status = run(['python3','-B',driver.parent/'emit.py',out,out/'native','--driver',driver],
                     cwd=lab,stdout=log,stderr=STDOUT)
    if status.returncode:
        print(args.mode,'the backend declined compilation',flush=True)
        print('\n'.join((out/'emit.log').read_text().splitlines()[-7:]),flush=True)
        return
    meta = json.loads((out/'native/metadata.json').read_text())
    report = meta.get('checked_phase_regions')
    if not report:
        reasons = [line for line in (out/'emit.log').read_text().splitlines()
                   if 'phase' in line and ('declin' in line or 'boundary' in line)]
        print(args.mode,'the compiler emitted the enclosing function',reasons,flush=True)
        return
    (out/'regions.json').write_text(json.dumps(report,indent=2)+'\n')
    suite = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = suite/'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    with (out/'link.log').open('w') as log:
        run(['/usr/bin/clang','-arch','arm64','-mmacosx-version-min=15.0','-Wl,-dead_strip',
             lab/'fixture-host.o',lab/'fixture-mech.a',out/'native/program.o',allocator,'-o',out/'worker'],
            cwd=lab,stdout=log,stderr=STDOUT,check=True)
    expected = dict(
        source=out/'fragment.mec', source_control=Path(freeze['source']), driver=driver,
        settings=out/'compiler.mcfg', canonical=out/'program.mecb',
        program=out/'native/program.o', worker=out/'worker', control=Path(freeze['worker']),
    )
    (out/'build-pins.json').write_text(json.dumps({k:digest(p) for k,p in expected.items()},indent=2)+'\n')
    print(args.mode,report,flush=True)


if __name__=='__main__':
    main()
