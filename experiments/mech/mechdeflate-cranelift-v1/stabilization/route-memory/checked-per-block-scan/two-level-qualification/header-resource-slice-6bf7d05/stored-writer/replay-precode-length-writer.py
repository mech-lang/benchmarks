#!/usr/bin/env python3
"""Replay the precode-length writer and its exact dynamic-header growth bound."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PRECODE = runpy.run_path(str(HERE / 'replay-precode-writer.py'))
COMMON = PRECODE['COMMON']


def length_probe():
    template = (HERE / 'precode-writer-probe.rs').read_text()
    start = '                    serde_json::json!({"blocks": plan.blocks().len(), "runs": runs.keys()'
    end = '"writers": header_runs::writer::derive(&shape, &phases, &runs, &codes, &widths, &lengths)})'
    if template.count(start) != 1 or template.count(end) != 1:
        raise ValueError('The precode writer probe has changed')
    begin = template.index(start)
    stop = template.index(end, begin) + len(end)
    proof = '''                    let items = header_runs::writer::derive(&shape, &phases, &runs, &codes, &widths, &lengths);
                    let trims = header_runs::precode::derive(&shape, &phases, &runs);
                    let length_writers = header_runs::precode::writer::derive(&shape, &phases, &trims, &items);
                    serde_json::json!({"blocks": plan.blocks().len(),
                        "certified_runs": runs.iter().filter_map(|(id, result)| result.is_ok().then_some(id)).collect::<Vec<_>>(),
                        "certified_trims": trims.keys().collect::<Vec<_>>(),
                        "writers": items,
                        "length_writers": length_writers})'''
    return template[:begin] + proof + template[stop:]


def positive(record, blocks, expected):
    if record['blocks'] != blocks or set(record['length_writers']) != set(expected):
        raise ValueError(f'Unexpected precode-length inventory: {record}')
    for iteration, (alphabet, trim, item, latch, header, first, second) in expected.items():
        result = record['length_writers'][iteration]
        fields = {
            'alphabet': alphabet,
            'trim': trim,
            'item_writer': item,
            'backedge': [latch, header],
            'flush_appends': [first, second],
            'explicit_width_bounds': [4, 19],
            'maximum_visits': 19,
            'maximum_active_visits': 18,
            'maximum_width_reads': 36,
            'maximum_added_bits': 54,
            'maximum_pending_bits': 61,
            'maximum_flush_bytes': [8, 7],
            'maximum_output_growth': 575,
        }
        if {name: result.get(name) for name in fields} != fields or str(item) not in record['writers']:
            raise ValueError(f'Changed length certificate for iteration {iteration}: {result}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='Compiler checkout containing both precode writer proofs')
    parser.add_argument('release_deps', type=Path, help='Target release/deps from the standard M1 CLI build')
    parser.add_argument('output', type=Path, help='New output directory')
    parser.add_argument('--engine', help='Exact mech_engine rlib basename if release/deps holds multiple builds')
    opts = parser.parse_args()
    checkout, deps, output = (path.resolve() for path in (opts.checkout, opts.release_deps, opts.output))
    files = COMMON['release_libraries'](deps, opts.engine)
    output.mkdir()
    probe, imported = COMMON['build_probe'](
        checkout, output, deps, files, name='precode-length-writer-probe', template=length_probe(),
    )
    digest = COMMON['digest']
    for source in ('header_precode.rs', 'header_pricing.rs', 'header_writer.rs', 'header_length_writer.rs'):
        relative = PRECODE['NESTED_TABLE'] / source
        imported[str(relative)] = digest(checkout / relative)

    python = [sys.executable, '-B']
    reduced = output / 'dynamic-header-writer-frontier.mec'
    frozen = output / 'frozen-level6.mec'
    subprocess.run(python + [HERE / 'reduce-dynamic-header-writer.py', checkout, reduced], check=True)
    with frozen.open('wb') as dest:
        subprocess.run(python + [checkout / 'libraries/mechdeflate/assemble-level6.py'], stdout=dest, check=True)
    sources = {reduced.name: PRECODE['REDUCED_DIGEST'], frozen.name: PRECODE['FROZEN_DIGEST']}
    for source in (reduced, frozen):
        if digest(source) != sources[source.name]:
            raise ValueError(f'{source}: frozen source identity changed')
    proofs = COMMON['proofs']
    evidence = {source.name: proofs(probe, source) for source in (reduced, frozen)}
    positive(evidence[reduced.name]['source'], 2153, {'24': (1, 23, 25, 1923, 1922, 1916, 2017)})
    positive(evidence[frozen.name]['source'], 21059, {
        '53': (26, 48, 54, 3908, 3907, 3895, 4002),
        '165': (138, 160, 166, 15788, 15787, 15775, 15882),
        '206': (179, 201, 207, 19970, 19969, 19957, 20064),
    })
    print(f'{reduced.name}: one length writer certified in both forms', flush=True)
    print(f'{frozen.name}: three length writers certified in both forms', flush=True)

    mutations = output / 'mutations'
    subprocess.run(python + [HERE / 'precode-length-writer-mutations.py', reduced, mutations], check=True)
    cases = sorted(mutations.glob('*.mec'))
    if len(cases) != 8:
        raise ValueError(f'Expected eight negative fixtures, found {len(cases)}')
    for case in cases:
        result = proofs(probe, case)
        original = result['source']
        if original['length_writers'] or len(original['certified_trims']) != 1 or len(original['writers']) != 1:
            raise ValueError(f'{case.stem}: expected trim and item proofs with a refused length writer: {result}')
        evidence[case.name] = result
        sources[case.name] = digest(case)
        print(f'{case.stem}: length writer refused in both forms', flush=True)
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
