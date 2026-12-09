#!/usr/bin/env python3
"""Replay the bounded stride-four literal writer and its refusal cases."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PRECODE = runpy.run_path(str(HERE / 'replay-precode-writer.py'))
COMMON = PRECODE['COMMON']
REDUCED_DIGEST = '3d54982718a9c558a67dffbd3bc5fb4e6519783df7d8b7c188ec3f692921e75e'


def literal_probe():
    source = (HERE / 'precode-writer-probe.rs').read_text()
    marker = '                mod header_runs;'
    path = '$MECH/' + str(PRECODE['NESTED_TABLE'])
    modules = f'''
                #[path = "{path}/stored_writer.rs"]
                mod stored_writer;
                #[path = "{path}/literal_quad.rs"]
                mod literal_quad;'''
    start = '                    serde_json::json!({"blocks": plan.blocks().len(), "runs": runs.keys()'
    end = '"writers": header_runs::writer::derive(&shape, &phases, &runs, &codes, &widths, &lengths)})'
    if source.count(start) != 1 or source.count(end) != 1 or source.count(marker) != 1:
        raise ValueError('The precode writer probe has changed')
    first = source.index(start)
    stop = source.index(end, first) + len(end)
    proof = '''                    let stored = stored_writer::derive(&shape);
                    let quads = literal_quad::derive(&shape, &stored, &phases, &runs);
                    serde_json::json!({"blocks": plan.blocks().len(),
                        "certified_runs": runs.iter().filter_map(|(id, result)| result.is_ok().then_some(id)).collect::<Vec<_>>(),
                        "stored_writers": stored.keys().collect::<Vec<_>>(),
                        "literal_quads": quads})'''
    return (source[:first] + proof + source[stop:]).replace(marker, marker + modules)


def positive(record, blocks, iteration, parent, outer, backedge, append, terminal, reads):
    if record['blocks'] != blocks or list(record['literal_quads']) != [str(iteration)] or len(record['stored_writers']) != 1:
        raise ValueError(f'Unexpected literal writer inventory: {record}')
    result = record['literal_quads'][str(iteration)]
    fields = {
        'parent': parent,
        'outer': outer,
        'backedge': backedge,
        'append': append,
        'next_prefix_append': terminal,
        'stride': 4,
        'maximum_span': 65535,
        'maximum_visits': 16384,
        'codebook_minimum_elements': 320,
        'maximum_bytes_per_visit': 8,
        'maximum_byte_growth': 131072,
    }
    fields.update(zip(('full_input_reads', 'partial_input_reads', 'full_code_reads', 'partial_code_reads'), reads))
    if {name: result.get(name) for name in fields} != fields:
        raise ValueError(f'Changed literal-quad certificate: {result}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='Compiler checkout containing the literal-quad proof')
    parser.add_argument('release_deps', type=Path, help='Target release/deps from the standard M1 CLI build')
    parser.add_argument('output', type=Path, help='New output directory')
    parser.add_argument('--engine', help='Exact mech_engine rlib basename if release/deps holds multiple builds')
    opts = parser.parse_args()
    checkout, deps, output = (path.resolve() for path in (opts.checkout, opts.release_deps, opts.output))
    files = COMMON['release_libraries'](deps, opts.engine)
    output.mkdir()
    probe, imported = COMMON['build_probe'](
        checkout, output, deps, files, name='literal-quad-probe', template=literal_probe(),
    )
    digest = COMMON['digest']
    for source in ('header_precode.rs', 'header_pricing.rs', 'header_writer.rs', 'header_length_writer.rs'):
        relative = PRECODE['NESTED_TABLE'] / source
        imported[str(relative)] = digest(checkout / relative)

    python = [sys.executable, '-B']
    reduced = output / 'literal-quad-writer-frontier.mec'
    frozen = output / 'frozen-level6.mec'
    subprocess.run(python + [HERE / 'reduce-literal-quad-writer.py', checkout, reduced], check=True)
    with frozen.open('wb') as dest:
        subprocess.run(python + [checkout / 'libraries/mechdeflate/assemble-level6.py'], stdout=dest, check=True)
    sources = {reduced.name: REDUCED_DIGEST, frozen.name: PRECODE['FROZEN_DIGEST']}
    for source in (reduced, frozen):
        if digest(source) != sources[source.name]:
            raise ValueError(f'{source}: frozen source identity changed')
    proofs = COMMON['proofs']
    evidence = {source.name: proofs(probe, source) for source in (reduced, frozen)}
    positive(evidence[reduced.name]['source'], 749, 9, 8, 0, [427, 426], 592, 694, (
        [446, 450, 456, 460], [520, 537, 559], [470, 480, 490, 499], [523, 540, 562],
    ))
    positive(evidence[frozen.name]['source'], 21059, 60, 59, 17, [4643, 4642], 4808, 4910, (
        [4662, 4666, 4672, 4676], [4736, 4753, 4775], [4686, 4696, 4706, 4715], [4739, 4756, 4778],
    ))
    print(f'{reduced.name}: one literal-quad writer certified in both forms', flush=True)
    print(f'{frozen.name}: one literal-quad writer certified in both forms', flush=True)

    mutations = output / 'mutations'
    subprocess.run(python + [HERE / 'literal-quad-mutations.py', reduced, mutations], check=True)
    cases = sorted(mutations.glob('*.mec'))
    if len(cases) != 9:
        raise ValueError(f'Expected nine negative fixtures, found {len(cases)}')
    for case in cases:
        result = proofs(probe, case)
        original = result['source']
        if original['literal_quads'] or len(original['stored_writers']) != 1:
            raise ValueError(f'{case.stem}: expected stored writer and refused quad writer: {result}')
        evidence[case.name] = result
        sources[case.name] = digest(case)
        print(f'{case.stem}: stored writer retained and quad writer refused in both forms', flush=True)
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
