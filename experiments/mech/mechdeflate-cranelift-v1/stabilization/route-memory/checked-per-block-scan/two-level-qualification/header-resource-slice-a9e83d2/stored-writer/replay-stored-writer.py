#!/usr/bin/env python3
"""Rebuild the stored-block source proof probe from an M1 release target."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUSTC = ['rustc', '+nightly-2026-03-03']
SOURCE_DIGESTS = {
    'stored_writer_frontier.mec': '80d52ed55541eea3f2a06c55893b5f7fb1a5b6831a9ae383e3d0099b20a55c7c',
    'frozen-level6.mec': 'c3870253b78a1073b52159ce26502c6d3b0023db19950ec351a8051177f08ed2',
}


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            result.update(chunk)
    return result.hexdigest()


def read(command, **options):
    return subprocess.check_output(command, text=True, **options).strip()


def release_libraries(deps, engine_name):
    engines = sorted(deps.glob('libmech_engine-*.rlib'))
    if engine_name:
        engines = [path for path in engines if path.name == engine_name]
    if len(engines) != 1:
        raise ValueError(f'Expected one standard-release engine rlib in {deps}. Use --engine if multiple builds share the directory.')
    engine, = engines
    metadata = read(RUSTC + ['-Z', 'ls=root', engine])
    if 'triple aarch64-apple-darwin' not in metadata.splitlines():
        raise ValueError(f'{engine.name} is not from a macOS arm64 release target')
    external_dependencies = re.findall(r'^\d+ (\w+)-([0-9a-f]+) hash ', metadata, re.MULTILINE)
    files = {'mech_engine': engine}
    for crate in ('mech_core', 'mech_syntax', 'serde', 'serde_json'):
        matches = [deps / f'lib{name}-{build}.rlib' for name, build in external_dependencies if name == crate]
        if len(matches) != 1 or not matches[0].is_file():
            raise ValueError(f'Cannot locate the exact {crate} rlib used by {engine.name}: {matches}')
        files[crate], = matches
    return files


def build_probe(checkout, output, deps, files, name='stored-writer-probe', template=None):
    if template is None:
        template = (HERE / f'{name}.rs').read_text()
    imported = {}

    def source_path(match):
        relative = match[1]
        path = checkout / relative
        imported[relative] = digest(path)
        return json.dumps(str(path), ensure_ascii=False)

    source = output / f'{name}.rs'
    source.write_text(re.sub(r'"\$MECH/([^"]+)"', source_path, template))
    executable = output / name
    command = RUSTC + [
        '--edition', '2024', '-C', 'strip=debuginfo', '-L', f'dependency={deps}',
        '--remap-path-prefix', f'{checkout}=/mech-src',
        '--remap-path-prefix', f'{output}=/proof-replay',
    ]
    for crate, path in files.items():
        command.extend(('--extern', f'{crate}={path}'))
    subprocess.run(command + [source, '-o', executable], check=True)
    return executable, imported


def proofs(probe, source):
    evidence = {}
    for line in read([probe, source]).splitlines():
        prefix, kind, value = line.split(' ', 2)
        if prefix != 'proof' or kind in evidence:
            raise ValueError(f'{source}: duplicate {kind} proof')
        evidence[kind] = json.loads(value)
    if set(evidence) != {'source', 'decoded'} or evidence['source'] != evidence['decoded']:
        raise ValueError(f'{source}: inconsistent original and decoded proofs: {evidence}')
    return evidence


def positive(evidence, source, iteration, backedge, parent, writes, projection):
    records = evidence['source']
    if list(records) != [str(iteration)]:
        raise ValueError(f'{source}: unexpected iterations: {list(records)}')
    record = records[str(iteration)]
    expected = {
        'backedge': backedge,
        'parent': parent,
        'header_appends': writes[:4],
        'payload': writes[4],
        'visits': 1,
        'maximum_header_bytes': 6,
        'maximum_payload_bytes': 65535,
        'parent_prefix_lane': 1,
        'parent_prefix_projection': projection,
        'parent_nonterminal_minimum_advance': 4096,
    }
    if {field: record.get(field) for field in expected} != expected:
        raise ValueError(f'{source}: changed certificate: {record}')
    print(f'{source.name}: {backedge}, {writes}; original and decoded agree', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='Compiler checkout containing the stored-writer proof')
    parser.add_argument('release_deps', type=Path, help='Target release/deps from the standard M1 CLI build')
    parser.add_argument('output', type=Path, help='New output directory')
    parser.add_argument('--engine', help='Exact mech_engine rlib basename if release/deps holds multiple builds')
    opts = parser.parse_args()
    checkout, deps, output = (path.resolve() for path in (opts.checkout, opts.release_deps, opts.output))
    files = release_libraries(deps, opts.engine)
    output.mkdir()
    probe, imported = build_probe(checkout, output, deps, files)
    reduced = output / 'stored_writer_frontier.mec'
    frozen = output / 'frozen-level6.mec'
    python = [sys.executable, '-B']
    subprocess.run(python + [HERE / 'reduce-stored-writer.py', checkout, reduced], check=True)
    with frozen.open('wb') as dest:
        subprocess.run(python + [checkout / 'libraries/mechdeflate/assemble-level6.py'], stdout=dest, check=True)
    for source in (reduced, frozen):
        if digest(source) != SOURCE_DIGESTS[source.name]:
            raise ValueError(f'{source}: frozen source identity changed')
    evidence = {source.name: proofs(probe, source) for source in (reduced, frozen)}
    positive(evidence[reduced.name], reduced, 7, [281, 280], 0, [317, 323, 328, 330, 331], 353)
    positive(evidence[frozen.name], frozen, 52, [3723, 3722], 17, [3759, 3765, 3770, 3772, 3773], 4957)
    mutations = output / 'mutations'
    subprocess.run(python + [HERE / 'stored-writer-mutations.py', reduced, mutations], check=True)
    cases = sorted(mutations.glob('*.mec'))
    if len(cases) != 11:
        raise ValueError(f'Expected 11 negative fixtures, found {len(cases)}')
    for case in cases:
        result = proofs(probe, case)
        if result['source']:
            raise ValueError(f'{case.stem}: unexpectedly certified: {result}')
        evidence[case.name] = result
        print(f'{case.stem}: both forms refused', flush=True)
    revision, tree = read(['git', 'show', '-s', '--format=%H %T', 'HEAD'], cwd=checkout).split()
    receipt = {
        'compiler_checkout': {'commit': revision, 'tree': tree, 'imported_source_sha256': imported},
        'rustc': read(RUSTC + ['-vV']),
        'release_dependencies': {crate: {'basename': path.name, 'sha256': digest(path)} for crate, path in files.items()},
        'probe_sha256': digest(probe),
        'source_sha256': SOURCE_DIGESTS | {case.name: digest(case) for case in cases},
        'proofs': evidence,
    }
    (output / 'proof-receipt.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
