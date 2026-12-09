#!/usr/bin/env python3
"""Replay the literal token terminal and initialized-prefix recurrence."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LITERAL = runpy.run_path(str(HERE / 'replay-literal-quad-writer.py'))
COMMON = LITERAL['COMMON']
PRECODE = LITERAL['PRECODE']


def terminal_probe():
    source = LITERAL['literal_probe']()
    module = '                mod literal_quad;'
    quad = '                    let quads = literal_quad::derive(&shape, &stored, &phases, &runs);'
    output = '                        "literal_quads": quads})'
    if any(source.count(marker) != 1 for marker in (module, quad, output)):
        raise ValueError('The literal-quad probe has changed')
    path = '$MECH/' + str(PRECODE['NESTED_TABLE'])
    source = source.replace(module, module + f'''
                #[path = "{path}/literal_terminal.rs"]
                mod literal_terminal;''')
    source = source.replace(quad, quad + '''
                    let items = header_runs::writer::derive(&shape, &phases, &runs, &codes, &widths, &lengths);
                    let precode = header_runs::precode::derive(&shape, &phases, &runs);
                    let header_lengths = header_runs::precode::writer::derive(&shape, &phases, &precode, &items);
                    let (terminals, prefixes) = literal_terminal::derive(&shape, &quads, &stored, &header_lengths);''')
    return source.replace(output, '''                        "literal_quads": quads,
                        "terminals": terminals,
                        "prefixes": prefixes})''')


def positive(record, blocks, quad, token, outer, word, append, flush, edge, overhead, fixed, dynamic, coded):
    frames = (record['literal_quads'], record['terminals'], record['prefixes'])
    if record['blocks'] != blocks or [list(frame) for frame in frames] != [[str(quad)], [str(token)], [str(outer)]]:
        raise ValueError(f'Unexpected literal terminal inventory: {record}')
    terminal = record['terminals'][str(token)]
    prefix = record['prefixes'][str(outer)]
    terminal_expected = {
        'literal_quad': quad,
        'end_symbol': word,
        'end_symbol_append': append,
        'final_flush': flush,
        'maximum_visits': 1,
        'maximum_byte_growth': 16,
    }
    prefix_expected = {
        'backedge': edge,
        'input_port': 0,
        'initial_prefix_port': 1,
        'token_terminal': token,
        'minimum_nonterminal_advance': 4096,
        'maximum_growth_per_input_byte': 2,
        'maximum_growth_per_block': overhead,
        'stored_maximum_overhead': 6,
        'fixed_header_append': fixed,
        'fixed_maximum_header_growth': 8 if fixed is not None else 0,
        'dynamic_header_writer': dynamic,
        'dynamic_maximum_header_growth': 575 if dynamic is not None else None,
        'inactive_coded_branch': coded,
    }
    if {name: terminal.get(name) for name in terminal_expected} != terminal_expected:
        raise ValueError(f'Changed terminal certificate: {terminal}')
    if {name: prefix.get(name) for name in prefix_expected} != prefix_expected:
        raise ValueError(f'Changed initialized-prefix certificate: {prefix}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='Compiler checkout containing the literal terminal proof')
    parser.add_argument('release_deps', type=Path, help='Target release/deps from the standard M1 CLI build')
    parser.add_argument('output', type=Path, help='New output directory')
    parser.add_argument('--engine', help='Exact mech_engine rlib basename if release/deps holds multiple builds')
    opts = parser.parse_args()
    checkout, deps, output = (path.resolve() for path in (opts.checkout, opts.release_deps, opts.output))
    files = COMMON['release_libraries'](deps, opts.engine)
    output.mkdir()
    probe, imported = COMMON['build_probe'](
        checkout, output, deps, files, name='literal-terminal-probe', template=terminal_probe(),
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
    sources = {reduced.name: LITERAL['REDUCED_DIGEST'], frozen.name: PRECODE['FROZEN_DIGEST']}
    for source in (reduced, frozen):
        if digest(source) != sources[source.name]:
            raise ValueError(f'{source}: frozen source identity changed')
    proofs = COMMON['proofs']
    evidence = {source.name: proofs(probe, source) for source in (reduced, frozen)}
    positive(evidence[reduced.name]['source'], 749, 9, 8, 0, 675, 694, 723, [22, 21], 22, None, None, None)
    positive(evidence[frozen.name]['source'], 21059, 60, 59, 17, 4891, 4910, 4939, [1150, 1149], 597, 3808, 53, 4152)
    print(f'{reduced.name}: literal terminal and outer prefix certified in both forms', flush=True)
    print(f'{frozen.name}: all three literal arms and outer prefix certified in both forms', flush=True)

    mutations = output / 'mutations'
    subprocess.run(python + [HERE / 'literal-terminal-mutations.py', reduced, mutations], check=True)
    cases = sorted(mutations.glob('*.mec'))
    if len(cases) != 5:
        raise ValueError(f'Expected five negative fixtures, found {len(cases)}')
    for case in cases:
        result = proofs(probe, case)
        original = result['source']
        if (not original['stored_writers'] or not original['literal_quads'] or original['prefixes']
                or bool(original['terminals']) != (case.stem == 'stale-outer-result')):
            raise ValueError(f'{case.stem}: unexpected acceptance or refusal: {result}')
        evidence[case.name] = result
        sources[case.name] = digest(case)
        print(f'{case.stem}: expected refusal in both forms with the quad proof retained', flush=True)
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
