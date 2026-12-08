"""Link the baseline, current Mech, and pinned libdeflate fixture workers."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from subprocess import run


HERE = Path(__file__).resolve().parent
TARGET = ['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0']


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Mech checkout')
    parser.add_argument('--compiler', type=Path, required=True, help='built Mech CLI')
    parser.add_argument('--reference', type=Path, required=True, help='pinned libdeflate source and support objects')
    parser.add_argument('--support', type=Path, required=True, help='pinned allocator source and object')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source, compiler, reference, support, output = (getattr(args, name).resolve() for name in (
        'source', 'compiler', 'reference', 'support', 'output'))
    output.mkdir()
    library = source / 'libraries/mechdeflate'
    runtime = source / 'hosts/gpu/src/native_artifact/compact_runtime/mod.rs'
    template = (HERE / 'mech-fixture.rs.in').read_text()
    (output / 'mech-fixture.rs').write_text(template.replace('"@COMPACT_RUNTIME@"', json.dumps(str(runtime))))
    copyfile(support / 'pinned_allocator.rs', output / 'pinned_allocator.rs')
    run(['rustc', '+nightly-2026-03-03', '--edition=2024', '--crate-type=staticlib', '-C', 'opt-level=3',
         '-C', 'panic=abort', '-o', output / 'fixture-mech.a', output / 'mech-fixture.rs'], check=True)
    run([*TARGET, '-O2', '-std=c17', '-Wall', '-Wextra', '-Werror', '-c', HERE / 'fixture-host.c',
         '-o', output / 'fixture-host.o'], check=True)
    link = [*TARGET, '-Wl,-dead_strip', output / 'fixture-host.o']
    allocator = support / 'mimalloc-2.1.7.o'
    pins = json.loads((HERE / 'build-pins.json').read_text())
    for name in ('libdeflate-alloc.o', 'libdeflate-arm.o', 'deploy.h'):
        assert sha256((reference / name).read_bytes()).hexdigest() == pins['reference'][name]
    assert sha256(allocator.read_bytes()).hexdigest() == pins['reference'][allocator.name]
    run(['/usr/bin/clang', '-arch', 'arm64', '-std=gnu11', '-O2', '-DNDEBUG', '-Wall', '-Werror',
         '-I', reference, '-c', reference / 'lib/deflate_compress.c', '-o', output / 'encoder.o'], check=True)
    assert sha256((output / 'encoder.o').read_bytes()).hexdigest() == pins['reference']['encoder.o']
    run([*TARGET, '-O2', '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-I', reference,
         '-c', HERE / 'libdeflate-fixture.c', '-o', output / 'libdeflate-fixture.o'], check=True)
    run([*link, output / 'libdeflate-fixture.o', output / 'encoder.o', reference / 'libdeflate-alloc.o',
         reference / 'libdeflate-arm.o', allocator, '-o', output / 'libdeflate'], check=True)

    default_config = output / 'baseline.mcfg'
    default_config.write_text('config := { schema: "mech.compact-compiler-config.v1" }\n')
    assemble = run_path(str(library / 'assemble-level6.py'))['assemble']
    shared = (library / 'mechdeflate.mec').read_bytes()
    for role, fragment, settings in (
        ('control', HERE / 'baseline-level6.mec', default_config),
        ('candidate', library / 'level6.mec', library / 'level6.mcfg'),
    ):
        assembled = output / f'{role}.mec'
        package = output / f'{role}-artifact'
        assembled.write_bytes(assemble(shared, fragment.read_bytes()))
        run([compiler, '--no-config', 'build', assembled, '--backend', 'cranelift', '--emit', 'compact-artifact',
             '--compiler-config', settings, '--out', package], check=True)
        run([*link, output / 'fixture-mech.a', package / 'program.o', allocator, '-o', output / role], check=True)


if __name__ == '__main__':
    main()
