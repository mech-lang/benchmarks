"""Pin Mech build identities before measurement and archive whole-process runs."""
import argparse
import json
import subprocess
from pathlib import Path

from lean_run import ROOT, atom, now, sha
from mech_aot_build import ARCHIVE, CURRENT, VERSIONS, source_path
from native_policy import check_recipe


def inspect(*args):
    return subprocess.check_output(args, text=True).strip()


def read(path):
    return json.loads(path.read_bytes())


def portable(doc, build, workspace):
    source = json.dumps(doc).replace(str(build), '$BUILD').replace(str(workspace), '$MECH').replace(str(ROOT), '$BENCHMARKS')
    if '/Users/' in source or '/private/tmp' in source:
        raise ValueError('Unmapped local directory')
    return json.loads(source)


def record(builds, workspace, destination, freeze, *, snapshot=CURRENT, fast_only=False, trials=8):
    if trials < 1:
        raise ValueError('Expected at least one trial')
    for variant in (('fast',) if fast_only else ('fast', 'compact', 'short')):
        build = builds if fast_only else builds / variant
        folder = destination if variant == 'fast' else destination / variant
        plan = read(build/'build.json')
        if plan['compiler_revision'] != VERSIONS[snapshot][0]:
            raise ValueError('Wrong compiler revision')
        if plan.get('variant', 'fast') != variant:
            raise ValueError('Wrong build variant')
        for b, program in plan['programs'].items():
            obj, = (build/b).glob('*.o')
            check_recipe(b, program, obj)
            for key, path in [('binary', build/b/'app'), ('object', obj),
                              ('source', source_path(snapshot, b, plan.get('variant')))]:
                if sha(path) != program[key+'_sha256']:
                    raise ValueError(f'{variant} {b} {key} changed')
        archived = portable(plan, build, workspace)
        if freeze:
            folder.mkdir(parents=True, exist_ok=True)
            if (folder/'build.json').exists() or (build/'runs.json').exists():
                raise ValueError('Freeze requires an unused destination and an untimed build')
            archived.update(frozen_utc=now(), trials=trials, controller_sha256=sha(Path(__file__).with_name('mech_aot_run.py')))
            atom(folder/'build.json', archived)
            continue
        pinned = read(folder/'build.json')
        if archived != {k:v for k,v in pinned.items() if k not in ('frozen_utc','trials','controller_sha256')}:
            raise ValueError('Build changed after freeze')
        runs = read(build/'runs.json')
        if (sha(build/'build.json') != runs['build_sha256'] or not runs['completed']
                or runs['runs'][0]['started_utc'] <= pinned['frozen_utc']
                or pinned['controller_sha256'] != sha(Path(__file__).with_name('mech_aot_run.py'))
                or runs['trials_requested'] != pinned['trials'] or (folder/'runs.json').exists()):
            raise ValueError('Run does not match frozen build')
        runs.update(started_utc=runs['runs'][0]['started_utc'], finished_utc=runs['runs'][-1]['finished_utc'],
                    build_sha256=sha(folder/'build.json'), power_settings=runs.pop('settings'),
                    hardware=inspect('sysctl','-n','hw.model','machdep.cpu.brand_string','hw.memsize'),
                    tool_versions={tool:inspect(tool, '--version') for tool in ('rustc','cargo','cc','python3')})
        atom(folder/'runs.json', portable(runs, build, workspace))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('builds', type=Path)
    parser.add_argument('workspace', type=Path)
    parser.add_argument('cohort', type=str)
    parser.add_argument('--freeze', action='store_true')
    parser.add_argument('--snapshot', choices=VERSIONS, default=CURRENT)
    parser.add_argument('--fast-only', action='store_true', help='Use one complete build directly')
    parser.add_argument('--trials', type=int, default=8, help='Sample count to pin at freeze')
    args = parser.parse_args()
    record(args.builds.resolve(), args.workspace.resolve(), ARCHIVE/args.cohort, args.freeze,
           snapshot=args.snapshot, fast_only=args.fast_only, trials=args.trials)
