"""Build Mech source-native AOT applications against one release compiler build."""
import argparse
import json
import os
from pathlib import Path
import subprocess

if __package__:
    from .native_policy import required_environment, floating_work, check_recipe
    from .lean_run import ROOT, FULL, sha, atom
else:
    from native_policy import required_environment, floating_work, check_recipe
    from lean_run import ROOT, FULL, sha, atom

ARCHIVE = ROOT / 'experiments/mech/native-aot'
CURRENT = '20261223-07'
SHORT = ('binarytrees', 'fannkuchredux', 'fasta', 'nbody')
COMPACT = {
    'binarytrees': 'mech-binarytrees-parallel/binarytrees-parallel.mec',
    'fannkuchredux': None,
    'fasta': 'mech-fasta-final-compact-v2/fasta.mec',
    'mandelbrot': None,
    'nbody': 'compact-baseline/nbody-matrix-short.mec',
    'pidigits': 'mech-pi-final-compact-signed/pidigits.mec',
    'regexredux': 'mech-regex-final-reuse-signed/regexredux.mec',
}
VERSIONS = {
    '20261224-02': ('2c084ec7120d0061a303b68c6abf32f4e1e26269', 0),
    '20261224-01': ('b65a5c4230ac59c4ca4122a96ca37c4176a45390', 0),
    '20261222-02': ('b94b00a55b8b10968c038b6ebf652f9908bfd7cc', 8),
    '20261222-03': ('2b491b163d04b857d6ef79b2f5592b50b6260e5f', 14),
    '20261222-04': ('9ddcff5e44a4f2446bdb564a0f55e54110e5e349', 14),
    '20261222-05': ('51a39af823c274e64d86a4717156d5272ca3d592', 14),
    '20261222-06': ('885c0cbfdbb3232232de07a8c8c43d54478aca35', 14),
    '20261223-01': ('4c1d0c335a567d44a972fa8ed65e31661420e4d3', 10),
    '20261223-02': ('fdc832e8a70427ee69c90c3f875936181a0b9d1b', 0),
    '20261223-03': ('40e071fb9f169a140c13fdd38ae73e6336d4356f', 0),
    '20261223-04': ('9b7ddb045c0308d4c77613f2b45a11c0929b4198', 0),
    '20261223-05': ('92bff862bfd813ea26a3505532c8268d86925133', 0),
    '20261223-06': ('37af385eaafc5e654c39779226467ec75e93d399', 0),
    CURRENT: ('ac1e2721b2432f16e164040dfe17def5d7c00d68', 0),
}


def sources(snapshot, benchmark):
    if snapshot == '20261224-01':
        if benchmark == 'binarytrees':
            return ARCHIVE / snapshot / 'source'
        if benchmark == 'fasta':
            return ARCHIVE / '20261223-07' / 'short/source'
        snapshot = '20261223-07'
    if snapshot in {'20261223-06', '20261223-07'}:
        snapshot = '20261223-05'
    if snapshot == '20261223-05':
        snapshot = '20261223-04'
    if snapshot == '20261223-04':
        snapshot = '20261223-03'
    if snapshot == '20261223-03':
        snapshot = '20261223-02'
    if snapshot == '20261223-02' and benchmark not in {'mandelbrot', 'nbody', 'fannkuchredux'}:
        snapshot = '20261223-01'
    if snapshot == '20261223-01' and benchmark not in {'binarytrees', 'mandelbrot'}:
        snapshot = '20261222-06'
    if snapshot == '20261222-06' and benchmark != 'binarytrees':
        snapshot = '20261222-05'
    # The fourth cohort tests a compiler-only change on the third cohort's programs.
    return ARCHIVE / ('20261222-03' if snapshot == '20261222-04' else snapshot) / 'source'


def source_path(snapshot, benchmark, variant=None):
    if variant:
        if snapshot != '20261223-07':
            raise ValueError('Compact set requires the 20261223-07 compiler')
        if variant == 'short':
            return ARCHIVE / snapshot / 'short/source' / (benchmark + '.mec')
        if COMPACT[benchmark] is None:
            return ARCHIVE / snapshot / 'compact/source' / (benchmark + '.mec')
        return ROOT / 'programs/mech' / benchmark / COMPACT[benchmark]
    return sources(snapshot, benchmark) / (benchmark + '.mec')


CARGO = ['cargo', 'build', '--offline', '--release', '-p', 'mech', '-p', 'mech-gpu',
         '--features', 'cranelift_build,mech-gpu/native-build,system_gmp',
         '--bin', 'mech', '--bin', 'mech-native-source', '--bin', 'mech-native-f64',
         '--bin', 'mech-native-map', '--message-format=json', '-j', '5']
APPLICATION_FEATURES = ['sequence-cli', 'system-gmp']
APPLICATION_CARGO = ['cargo', 'build', '--offline', '--release', '-p', 'mech-gpu',
                     '--lib', '--no-default-features', '--features', ','.join(APPLICATION_FEATURES),
                     '--message-format=json', '-j', '5']


def cargo_artifacts(argv, workspace, env):
    result = subprocess.run(argv, cwd=workspace, env=env, text=True, stdout=subprocess.PIPE)
    artifacts = {}
    for line in result.stdout.splitlines():
        record = json.loads(line)
        if record['reason'] == 'compiler-message':
            print(record['message']['rendered'])
        if record['reason'] != 'compiler-artifact':
            continue
        name = record['target']['name']
        if record.get('executable'):
            artifacts[name] = Path(record['executable'])
        elif name in {'mech_gpu', 'serde_json'}:
            artifacts[name] = next(Path(p) for p in record['filenames'] if p.endswith('.rlib'))
    result.check_returncode()
    return artifacts


def build(workspace, destination, gmp, snapshot=CURRENT, *, variant=None):
    revision, schedule = VERSIONS[snapshot]
    env = dict(os.environ, CARGO_PROFILE_RELEASE_DEBUG='0', CARGO_INCREMENTAL='0',
               C_INCLUDE_PATH=str(gmp / 'include'), LIBRARY_PATH=str(gmp / 'lib'))
    strict = snapshot >= '20261223-01'
    if strict:
        # Admit only the compiler switches in the recorded recipe.
        env = {k: v for k, v in env.items() if not k.startswith('MECH_')}
    def command(*args, environment=None):
        argv = [str(x) for x in args]
        subprocess.run(argv, check=True, cwd=workspace, env={**env, **(environment or {})})
        return argv
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=workspace, text=True).strip()
    if git('rev-parse', 'HEAD') != revision or git('status', '--porcelain','--untracked-files=no'):
        raise RuntimeError('Expected a clean Mech checkout at ' + revision)
    destination.mkdir(parents=True, exist_ok=False)
    artifacts = cargo_artifacts(CARGO, workspace, env)
    for name in ['mech', 'mech-native-map', 'mech-native-f64', 'mech-native-source']:
        if not artifacts[name].is_file() or not os.access(artifacts[name], os.X_OK):
            raise RuntimeError(f'Compiler artifact is not executable: {artifacts[name]}')
    plan = dict(compiler_revision=revision, compiler_command=CARGO, compiler_files={
        k: sha(artifacts[k]) for k in ['mech', 'mech-native-map', 'mech-native-f64','mech-native-source','mech_gpu','serde_json']},
        programs={})
    runtime = artifacts
    if snapshot >= '20261223-07':
        # Link exactly the runtime features requested by the generated applications.
        # A joint Cargo invocation would also enable the compiler's dependencies.
        import tomllib
        runtime = cargo_artifacts(APPLICATION_CARGO, workspace, env)
        plan['application_runtime_command'] = APPLICATION_CARGO
        plan['application_runtime_files'] = {k: sha(runtime[k]) for k in ['mech_gpu', 'serde_json']}
    if variant:
        plan['variant'] = variant
    for b in {None: FULL, 'compact': COMPACT, 'short': SHORT}[variant]:
        src = source_path(snapshot, b, variant)
        out = destination / b
        app = out / 'app'
        settings = required_environment(b)
        if b in {'nbody','mandelbrot'}:
            out.mkdir()
            obj = out / 'main.o'
            if b == 'nbody':
                options = ['--pack-state-tails', '--schedule-regions', str(schedule)] if schedule else []
                if not strict:
                    options = ['--fp-contract', '--algebraic-powers', '--pack-state-tails',
                               '--simplify-square-seeds', '--schedule-regions', str(schedule)]
                emit = command(artifacts['mech-native-f64'], '0', src, 'emit-cranelift-simd',
                               out/'main.c', obj, *options)
            else:
                options = ['--square-document'] if strict else [
                    'done', 'inside', 'width', 'pixel,row', '--fp-contract-loop', '--packed-bits']
                emit = command(artifacts['mech-native-map'], src, 'emit-cranelift-simd',
                               out/'main.c', obj, *options)
            link = command('cc','-O3','-mcpu=native','-ffp-contract=off',out/'main.c',obj,'-lm','-pthread','-o',app)
        else:
            flags = ['--scalar'] if b=='knucleotide' else []
            if b=='spectralnorm':
                settings = ({'MECH_NUMERIC_ROWS': '16', 'MECH_NUMERIC_UNROLL': '2'} if snapshot >= '20261223-07' else
                            {'MECH_NUMERIC_ROWS': '16', 'MECH_NUMERIC_UNROLL': '4'} if snapshot in {'20261223-05', '20261223-06'} else
                            {'MECH_NUMERIC_ROWS': '12', 'MECH_NUMERIC_UNROLL': '4'} if snapshot == '20261223-04' else
                            {'MECH_NUMERIC_ROWS': '8'} if strict else
                            {'MECH_NUMERIC_UNROLL': '4', 'MECH_NUMERIC_ROWS': '4'})
            emit = command(artifacts['mech-native-source'],src,'emit',out,*flags,environment=settings)
            if snapshot >= '20261223-07':
                dep = tomllib.loads((out/'Cargo.toml').read_text())['dependencies']['mech-gpu']
                if dep.get('default-features', True) or sorted(dep['features']) != APPLICATION_FEATURES:
                    raise ValueError(f'Runtime feature mismatch for {b}')
            obj, = out.glob('mech-*.o')
            link = command('rustc','--edition=2024','--crate-name','application','-C','opt-level=3',
                           '-C','strip=symbols','-C','target-cpu=native','-L','dependency='+str(runtime['serde_json'].parent),
                           '--extern','mech_gpu='+str(runtime['mech_gpu']),'--extern','serde_json='+str(runtime['serde_json']),
                           '-L','native='+str(gmp/'lib'),'-C','link-arg='+str(obj),out/'src/main.rs','-o',app)
        plan['programs'][b] = dict(emit=emit, link=link, environment=settings, source_sha256=sha(src),
                                   object_sha256=sha(obj), binary_sha256=sha(app), binary_bytes=app.stat().st_size)
        if b == 'fasta':
            plan['programs'][b]['floating_work'] = floating_work(obj)
        check_recipe(b, plan['programs'][b])
        print(b,plan['programs'][b]['binary_bytes'],flush=True)
        atom(destination/'build.json',plan)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--gmp',type=Path,default=Path('/opt/homebrew/opt/gmp'))
    parser.add_argument('--snapshot', choices=VERSIONS, default=CURRENT)
    group = parser.add_mutually_exclusive_group()
    for variant in ('compact', 'short'):
        group.add_argument('--' + variant, dest='variant', action='store_const', const=variant,
                           help='Build the ' + variant + ' source set')
    args = parser.parse_args()
    build(args.workspace.resolve(),args.destination.resolve(),args.gmp.absolute(), args.snapshot,
          variant=args.variant)
