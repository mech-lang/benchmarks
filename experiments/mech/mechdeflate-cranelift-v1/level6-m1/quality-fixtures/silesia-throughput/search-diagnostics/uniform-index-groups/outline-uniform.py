"""Build or replay eager word extension in the checked parser region."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copy2
from subprocess import STDOUT, run

STAGE = Path(__file__).resolve().parent
LAB = STAGE.parent.parent
SUITE = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
ALLOCATOR = SUITE / 'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def emit(driver, artifact):
    with (artifact / 'emit.log').open('w') as log:
        run(['python3', '-B', driver.parent / 'emit.py', artifact, artifact / 'native', '--driver', driver],
            cwd=LAB, stdout=log, stderr=STDOUT, check=True)
    with (artifact / 'link.log').open('w') as log:
        run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
             LAB / 'fixture-host.o', LAB / 'fixture-mech.a', artifact / 'native/program.o', ALLOCATOR,
             '-o', artifact / 'worker'], cwd=LAB, stdout=log, stderr=STDOUT, check=True)


def paths(artifact):
    return dict(source=artifact / 'fragment.mec', settings=artifact / 'compiler.mcfg',
                canonical=artifact / 'program.mecb', program=artifact / 'native/program.o',
                worker=artifact / 'worker')


def build(driver, freeze):
    bounds = json.loads((STAGE / 'regional-layout/matched-boundaries.json').read_text())['uniform-seven']
    input = STAGE / 'uniform-seven'
    out = STAGE / 'uniform-seven-outlined'
    out.mkdir()
    copy2(input / 'fragment.mec', out / 'fragment.mec')
    (out / 'program.mecb').symlink_to(input / 'program.mecb')
    config = (input / 'compiler.mcfg').read_text()
    anchor = '  legacy: [\n'
    assert config.count(anchor) == 1
    options = {
        'MECH_COMPACT_CHECKED_PHASE_WINDOWS': f"{bounds['entry']}:{bounds['normal_exit']}:-",
        'MECH_COMPACT_REGION_REGISTER_INPUTS': '1',
        'MECH_COMPACT_PHASE_CAPTURE_REPORT': str(out / 'capture-report'),
    }
    added = ''.join(f'    {{ name: "{name}" value: "{value}" }}\n' for name, value in options.items())
    (out / 'compiler.mcfg').write_text(config.replace(anchor, anchor + added))
    emit(driver, out)
    metadata = json.loads((out / 'native/metadata.json').read_text())
    regions = metadata['checked_phase_regions']
    assert len(regions) == 1 and len(regions[0]['headers']) == 1
    (out / 'regions.json').write_text(json.dumps(regions, indent=2) + '\n')
    identities = {**paths(out), 'driver': driver, 'control': Path(freeze['worker'])}
    (out / 'build-pins.json').write_text(json.dumps({k: digest(v) for k, v in identities.items()}, indent=2) + '\n')
    print(out, regions, flush=True)


def replay(driver, artifact):
    settings = artifact / 'compiler.mcfg'
    pins = json.loads((artifact / 'build-pins.json').read_text())
    for key, path in {'driver': driver, **paths(artifact)}.items():
        if key not in ('program', 'worker'):
            assert digest(path) == pins[key]
    config, count = re.subn(r'(MECH_COMPACT_PHASE_CAPTURE_REPORT" value: ")[^"]+',
                            lambda match: match[1] + str(artifact / 'capture-report'),
                            settings.read_text())
    assert count == 1
    settings.write_text(config)
    emit(driver, artifact)
    result = {key: digest(paths(artifact)[key]) for key in ('program', 'worker')}
    assert all(result[key] == pins[key] for key in result)
    print(json.dumps(result, indent=2))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path)
    args = parser.parse_args()
    freeze = json.loads((STAGE / 'starting-qualification.json').read_text())
    driver = Path(freeze['compiler_driver'])
    if args.replay:
        replay(driver, args.replay.resolve())
    else:
        build(driver, freeze)


if __name__ == '__main__':
    main()
