#!/usr/bin/env python3
"""Replay the published reduced stored writer from source and decoded plans."""

import argparse
import json
from pathlib import Path
import runpy


def mutations(source, output):
    text = source.read_text()
    target = output / 'mutations'
    target.mkdir(exist_ok=True)
    cases = []
    for name, before, after in [
        ('constant-reserve', 'bytes := sequence/reserve(output, deflate-compress-bound(length))',
         'bytes := sequence/reserve(output, 0u64)'),
        ('bypassed-stored-child', 'step := block-store-at(bytes, bitbuf, bitcount, input, begin, end, flag)',
         'step := ((begin == 0u64)? | true => block-store-at(bytes, bitbuf, bitcount, input, begin, end, flag)'
         ' | false => {bytes: bytes, bitbuf: bitbuf, bitcount: bitcount})'),
        ('stale-payload-prefix', 'payload := sequence/append-sublist(header3, input, in-next, length)',
         'payload := sequence/append-sublist(header2, input, in-next, length)'),
        ('wrong-payload-source', 'payload := sequence/append-sublist(header3, input, in-next, length)',
         'payload := sequence/append-sublist(header3, bytes, in-next, length)'),
        ('wider-clip', 'limit := begin + bt-minimum(length - begin, 65535u64)',
         'limit := begin + bt-minimum(length - begin, 65536u64)'),
        ('stale-sampler-reduction', 'out := optimal-used-count(sampled, 0u64, 0u64).',
         'out := optimal-used-count(used, 0u64, 0u64).'),
        ('short-sampler-initializer', 'used := [0u8 | i <- 0u64..=255u64]',
         'used := [0u8 | i <- 0u64..=254u64]'),
        ('stale-public-result', 'out := written.bytes.', 'out := output.'),
    ]:
        assert text.count(before) == 1, name
        case = target / f'{name}.mec'
        case.write_text(text.replace(before, after, 1))
        cases.append(case)
    return cases


def verify(results, stored, literal, evaluate):
    fixture = results[stored.name]['source']
    case = fixture['stored_candidate']['Ok']
    assert fixture['blocks'] == 362
    assert len(case['actions']) == 356
    assert case['writer']['result']['row'] == {'at': 361, 'value': 1461}
    assert case['writer']['block_result']['frame'] == {'at': 345, 'value': 1422}
    assert case['writer']['returned']['frame'] == {'at': 359, 'value': 1298}
    assert set(case['backing']) == {'16', '92', '193', '317', '323', '328', '330', '331'}
    expected = {0: (19, 20), 1: (53, 55), 2: (61, 62), 3: (112, 113),
                4: (154, 156), 5: (162, 163), 6: (213, 214), 7: (280, 281)}
    actual = {s['source']: (s['header'], s['latch']) for s in case['writer']['scopes']}
    assert actual == expected, actual
    for name in (stored.name, 'constant-reserve.mec'):
        fixture = results[name]['source']
        writer = fixture['stored_candidate']['Ok']['writer']
        span, = (e for e in writer['effects'] if 'AppendSpan' in e['kind'])
        bounds = span['kind']['AppendSpan']['source']
        for n in (0, 1, 4096, 4097, 8192, 65535, 65536, 2*65535+1):
            for p in (0, 17):
                values = evaluate(fixture['stored_work_dag'], [n, p])
                blocks = 1 + max(n - 1, 0) // 4096
                assert values[writer['blocks']] == blocks
                assert values[writer['initial']['extent']['exact']] == p
                assert values[writer['result']['extent']['upper']] == p + n + 6*blocks
                assert values[bounds['maximum_bytes']] == min(n, 65535)
                assert values[bounds['whole_call_maximum_bytes']] == n
                assert values[span['copy_bytes']] == p + n + 6*blocks
                if name == 'constant-reserve.mec':
                    assert values[writer['initial']['extent']['reservation']] == p
    negatives = {
        'bypassed-stored-child': (285, 'stored child must cover each successful caller visit'),
        'stale-payload-prefix': (0, 'expected one stored child and its sampled outer traversal'),
        'wrong-payload-source': (0, 'expected one stored child and its sampled outer traversal'),
        'wider-clip': (0, 'expected one stored child and its sampled outer traversal'),
        'stale-sampler-reduction': (112, 'stored/literal traversal has an uncovered iteration'),
        'short-sampler-initializer': (53, 'stored/literal traversal has an uncovered iteration'),
        'stale-public-result': (360, 'stored writer must publish the exact final prefix'),
    }
    for name, expected in negatives.items():
        actual = results[f'{name}.mec']['source']['stored_candidate']['Err']
        assert actual == list(expected), (name, actual)
    if literal is not None:
        fixture = results[literal.name]['source']
        assert 'Err' in fixture['stored_candidate']
        assert len(fixture['candidate']['Ok']['actions']) == 740
        assert fixture['candidate']['Ok']['result']['row'] == {'at': 748, 'value': 1103}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path)
    parser.add_argument('release_deps', type=Path)
    parser.add_argument('compiler_config', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('stored_source', type=Path)
    parser.add_argument('--literal-source', type=Path)
    parser.add_argument('--reduced-replay', required=True, type=Path)
    parser.add_argument('--writer-harness', required=True, type=Path)
    parser.add_argument('--baseline', required=True, type=Path)
    parser.add_argument('--engine')
    args = parser.parse_args()
    checkout, deps, config, output = (
        path.resolve() for path in (args.checkout, args.release_deps, args.compiler_config, args.output)
    )
    # The only field in the published config is its schema. It selects no
    # non-default source planning choices in this independent plan replay.
    assert config.read_text().strip() == 'config := {schema: "mech.compact-compiler-config.v1"}'
    reduced = runpy.run_path(str(args.reduced_replay.resolve()))
    template, baseline = reduced['derive_template'](checkout, args.writer_harness.resolve(), args.baseline.resolve())
    marker = '        serde_json::json!({"blocks":plan.blocks().len(), "candidate":candidate, "work_dag":dag.records()})'
    assert template.count(marker) == 1
    template = template.replace(marker, '''
        let mut stored_dag = crate::native_artifact::program::compact_invocation::production_work::WorkDag::default();
        let stored_candidate = reduced_literal_entry::stored::derive(&shape, &mut stored_dag, &planning);
        serde_json::json!({
            "blocks": plan.blocks().len(),
            "candidate": candidate, "work_dag": dag.records(),
            "stored_candidate": stored_candidate, "stored_work_dag": stored_dag.records(),
        })
''')
    common = baseline['COMMON']
    files = common['release_libraries'](deps, args.engine)
    files['arrayvec'], = deps.glob('libarrayvec-*.rlib')
    common['build_probe'].__globals__['RUSTC'] += ['--cfg', 'feature="canonical-native-program"']
    output.mkdir(exist_ok=True)
    executable, imports = common['build_probe'](
        checkout, output, deps, files, name='stored-entry-probe', template=template,
    )
    writer = runpy.run_path(str(args.writer_harness.resolve()))
    nested = writer['NESTED']
    for name in ('mod.rs', 'reduced_stored_entry.rs', 'writer_reduced_stored.rs'):
        path = nested / name
        imports[str(path)] = common['digest'](checkout / path)
    stored = args.stored_source.resolve()
    assert common['digest'](stored) == common['SOURCE_DIGESTS']['stored_writer_frontier.mec']
    cases = [stored, *mutations(stored, output)]
    literal = args.literal_source.resolve() if args.literal_source else None
    if literal is not None:
        assert common['digest'](literal) == baseline['LITERAL']['REDUCED_DIGEST']
        cases.append(literal)
    results = {case.name: common['proofs'](executable, case) for case in cases}
    verify(results, stored, literal, writer['evaluate'])
    (output / 'stored-entry.json').write_text(json.dumps({
        'compiler_config_sha256': common['digest'](config),
        'sources': {case.name: common['digest'](case) for case in cases},
        'compiler_modules': imports,
        'release_dependencies': {path.name: common['digest'](path) for path in files.values()},
        'results': results,
    }, indent=2) + '\n')
    for case, result in results.items():
        proof = result['source']['stored_candidate']
        print(case, proof.get('Err') or ('closed', len(proof['Ok']['actions'])))


if __name__ == '__main__':
    main()
