#!/usr/bin/env python3
"""Replay the packed precode-item writer and its source-level refusal cases."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
COMMON = runpy.run_path(str(HERE / 'replay-stored-writer.py'))
REDUCED_DIGEST = 'aa4fd30dbebe36646dd903015c80f4ee69d9d745846a9628fd4b9e1dbe422e36'
FROZEN_DIGEST = COMMON['SOURCE_DIGESTS']['frozen-level6.mec']
NESTED_TABLE = Path('hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table')


def positive(record, blocks, expected):
    if record['blocks'] != blocks or set(record['writers']) != set(expected):
        raise ValueError(f'Unexpected writer inventory: {record}')
    for iteration, (producer, alphabet, latch, header, append) in expected.items():
        result = record['writers'][iteration]
        fields = {
            'producer': producer,
            'alphabet': alphabet,
            'backedge': [latch, header],
            'append': append,
            'maximum_items': 320,
            'maximum_visits': 321,
            'maximum_item_bits': 14,
            'maximum_pending_bits': 21,
            'maximum_append_bytes': 2,
            'maximum_total_append_bytes': 560,
        }
        if {name: result.get(name) for name in fields} != fields:
            raise ValueError(f'Changed certificate for iteration {iteration}: {result}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='Compiler checkout containing the precode-item writer proof')
    parser.add_argument('release_deps', type=Path, help='Target release/deps from the standard M1 CLI build')
    parser.add_argument('output', type=Path, help='New output directory')
    parser.add_argument('--engine', help='Exact mech_engine rlib basename if release/deps holds multiple builds')
    opts = parser.parse_args()
    checkout, deps, output = (path.resolve() for path in (opts.checkout, opts.release_deps, opts.output))
    files = COMMON['release_libraries'](deps, opts.engine)
    output.mkdir()
    probe, imported = COMMON['build_probe'](checkout, output, deps, files, name='precode-writer-probe')
    digest = COMMON['digest']
    for file in ('header_precode.rs', 'header_pricing.rs', 'header_writer.rs'):
        relative = NESTED_TABLE / file
        imported[str(relative)] = digest(checkout / relative)

    python = [sys.executable, '-B']
    reduced = output / 'dynamic-header-writer-frontier.mec'
    frozen = output / 'frozen-level6.mec'
    subprocess.run(python + [HERE / 'reduce-dynamic-header-writer.py', checkout, reduced], check=True)
    with frozen.open('wb') as dest:
        subprocess.run(python + [checkout / 'libraries/mechdeflate/assemble-level6.py'], stdout=dest, check=True)
    sources = {reduced.name: REDUCED_DIGEST, frozen.name: FROZEN_DIGEST}
    for source in (reduced, frozen):
        if digest(source) != sources[source.name]:
            raise ValueError(f'{source}: frozen source identity changed')
    proofs = COMMON['proofs']
    evidence = {source.name: proofs(probe, source) for source in (reduced, frozen)}
    positive(evidence[reduced.name]['source'], 2153, {'25': (21, 1, 2029, 2028, 2125)})
    positive(evidence[frozen.name]['source'], 21059, {
        '54': (46, 26, 4017, 4016, 4113),
        '166': (158, 138, 15897, 15896, 15993),
        '207': (199, 179, 20079, 20078, 20175),
    })
    print(f'{reduced.name}: one writer certified in both forms', flush=True)
    print(f'{frozen.name}: three writers certified in both forms', flush=True)

    mutations = output / 'mutations'
    subprocess.run(python + [HERE / 'precode-writer-mutations.py', reduced, mutations], check=True)
    cases = sorted(mutations.glob('*.mec'))
    if len(cases) != 7:
        raise ValueError(f'Expected seven negative fixtures, found {len(cases)}')
    for case in cases:
        result = proofs(probe, case)
        if result['source']['writers'] or not result['source']['certified_runs']:
            raise ValueError(f'{case.stem}: expected certified producer and refused writer: {result}')
        evidence[case.name] = result
        sources[case.name] = digest(case)
        print(f'{case.stem}: producer certified and writer refused in both forms', flush=True)
    read = COMMON['read']
    revision, tree = read(['git', 'show', '-s', '--format=%H %T', 'HEAD'], cwd=checkout).split()
    receipt = {
        'compiler_checkout': {'commit': revision, 'tree': tree, 'imported_source_sha256': imported},
        'rustc': read(COMMON['RUSTC'] + ['-vV']),
        'release_dependencies': {crate: {'basename': path.name, 'sha256': digest(path)} for crate, path in files.items()},
        'probe_sha256': digest(probe),
        'source_sha256': sources,
        'proofs': evidence,
    }
    (output / 'proof-receipt.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
