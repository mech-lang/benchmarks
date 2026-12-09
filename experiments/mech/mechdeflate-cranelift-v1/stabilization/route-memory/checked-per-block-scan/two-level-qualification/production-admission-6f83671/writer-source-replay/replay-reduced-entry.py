#!/usr/bin/env python3
"""Derive the reduced stored/literal candidate from source and decoded plans."""
import argparse
import json
from pathlib import Path
import runpy


def derive_template(checkout, writer, baseline_path):
    baseline = runpy.run_path(str(baseline_path))
    harness = runpy.run_path(str(writer))
    source = harness['probe_source'](baseline, checkout)
    close = '\n        }\n    }\n}\nuse mech_engine::CanonicalSourceFrontend;'
    assert source.count('        pub mod checked_entry {') == source.count(close) == 1
    source = source.replace('        pub mod checked_entry {',
                            '        pub mod compact {\n        pub mod checked_entry {', 1)
    source = source.replace(close,
                            '\n        }\n        }\n        pub use compact::checked_entry;\n    }\n}\n'
                            'use mech_engine::CanonicalSourceFrontend;', 1)
    nested = harness['NESTED']
    planner = (checkout / nested / 'mod.rs').read_text()
    types = planner[planner.index('#[derive(Serialize)]'):planner.index('struct ResourceMembers')]
    proof = planner[planner.index('\nfn prove('):]
    planning = planner[planner.index('pub(super) struct Planning {'):planner.index('\nimpl Planning')]
    fields = ['decisions', 'reductions', 'stored_writers', 'literal_quads', 'literal_terminals',
              'literal_prefixes', 'header_item_writers', 'header_length_writers']
    members = '\n'.join(line for line in planning.splitlines() if line.strip().split(':')[0] in fields)
    inventory = planner[planner.index('        let plan = facts.plan();'):planner.index('        let mut shape = Shape::new(facts, None);')]
    reductions = planner[planner.index('        let reducers:'):planner.index('        let mut tally_writes')]
    bounds = planner[planner.index('        let buffer_calls = facts.unsigned_buffer_calls();'):planner.index('        let scanned_cursors')]
    marker = '                pub fn probe('
    assert source.count(marker) == 1
    source = source.replace(marker, f'''
                use shapes::Initializer;
                #[path = "$MECH/{nested}/reduction.rs"]
                mod reduction;
                #[path = "$MECH/{nested}/reduced_literal_entry.rs"]
                mod reduced_literal_entry;
                {types}
                struct Planning {{
                    {members}
                }}
                {proof}
                pub fn probe(''')
    marker = '                    let writer_resources ='
    start = source.index(marker)
    stop = source.index('\n                }', start)
    return source[:start] + f'''
        {inventory}
        {reductions}
        {bounds}
        let planning = Planning {{
            decisions, reductions, stored_writers: stored, literal_quads: quads,
            literal_terminals: terminals, literal_prefixes: prefixes,
            header_item_writers: items, header_length_writers: header_lengths,
        }};
        let candidate = reduced_literal_entry::derive(&shape, &mut dag, &planning);
        serde_json::json!({{"blocks":plan.blocks().len(), "candidate":candidate, "work_dag":dag.records()}})
    ''' + source[stop:], baseline


def cases_for(reduced, output):
    source = reduced.read_text()
    mutations = output / 'mutations'
    mutations.mkdir(exist_ok=True)
    cases = [reduced]
    for name, before, after in [
        ('nonzero-capacity-empty-tokens', 'tokens := sequence/with-capacity(0u64, 0u64)',
         'tokens := sequence/with-capacity(0u64, 17u64)'),
        ('extra-codebook-reservation', 'fixed := sequence/reserve(deflate-fixed-main-codewords, 0u64)',
         'fixed := sequence/reserve(deflate-fixed-main-codewords, 5u64)'),
        ('wrong-token-count', '0u64, sequence/length(tokens)))', '0u64, sequence/length(tokens) + 1u64))'),
        ('nonempty-token-seed', 'tokens := sequence/with-capacity(0u64, 0u64)',
         'empty := sequence/with-capacity(0u64, 0u64)\n  tokens := sequence/append(empty, 0u64)'),
        ('stale-sampler-reduction', 'out := optimal-used-count(sampled, 0u64, 0u64).',
         'out := optimal-used-count(used, 0u64, 0u64).'),
        ('short-sampler-initializer', 'used := [0u8 | i <- 0u64..=255u64]',
         'used := [0u8 | i <- 0u64..=254u64]'),
        ('variable-codebook-reservation', 'fixed := sequence/reserve(deflate-fixed-main-codewords, 0u64)',
         'fixed := sequence/reserve(deflate-fixed-main-codewords, length)'),
        ('stale-public-result', 'out := written.bytes.', 'out := output.'),
    ]:
        if source.count(before) != 1:
            raise ValueError(f'{name}: missing unique reduced-source anchor')
        case = mutations / f'{name}.mec'
        case.write_text(source.replace(before, after, 1))
        cases.append(case)
    return cases


def verify(results, reduced_name, evaluate):
    positives = {
        reduced_name: (0, 320),
        'nonzero-capacity-empty-tokens.mec': (17, 320),
        'extra-codebook-reservation.mec': (0, 325),
    }
    for name, (capacity, reservation) in positives.items():
        source = results[name]['source']
        candidate = source['candidate']['Ok']
        def value(expr, n=0, p=0):
            return evaluate(source['work_dag'], [n, p])[expr]

        assert candidate['result']['row']['at'] == 748
        assert len(candidate['actions']) == 740
        assert set(candidate['backing']) == {'1','2','18','96','197','327','333','338','340','341','592','694','723'}
        assert candidate['backing']['341']['payload']['at'] == 341
        for site in (391, 398, 637, 651, 659):
            assert 'Inactive' in candidate['actions'][str(site)]
        tokens = candidate['empty_tokens']
        assert tokens['count']['at'] == 359
        assert value(tokens['initial']['extent']['exact']) == 0
        assert value(tokens['initial']['extent']['reservation']) == capacity
        fixed = candidate['actions']['1']['Reserve']
        assert value(fixed['result']['extent']['exact']) == 320
        assert value(fixed['result']['extent']['reservation']) == reservation
        assert value(fixed['copy_bytes']) == 1280
        for n in (0, 1, 4096, 4097, 65535, 65536):
            blocks = 1 + max(n - 1, 0) // 4096
            assert value(candidate['writer']['blocks'], n) == blocks
            assert value(candidate['result']['extent']['upper'], n, 17) == 17 + 2*n + 22*blocks
        expected_scopes = {1: 257, 2: 513, 3: 257, 4: 257, 5: 513, 6: 257}
        for scope in candidate['writer']['scopes']:
            if scope['source'] in expected_scopes:
                assert scope['domain'] == 'PerActivation'
                assert value(scope['active']) + value(scope['terminal']) == expected_scopes.pop(scope['source'])
        assert not expected_scopes
    negatives = {
        'nonempty-token-seed.mec': 0,
        'short-sampler-initializer.mec': 57,
        'stale-public-result.mec': 747,
        'stale-sampler-reduction.mec': 116,
        'variable-codebook-reservation.mec': 20,
        'wrong-token-count.mec': 0,
    }
    for name, site in negatives.items():
        assert results[name]['source']['candidate']['Err'][0] == site


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path)
    parser.add_argument('release_deps', type=Path)
    parser.add_argument('reduced_source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--writer-harness', required=True, type=Path)
    parser.add_argument('--baseline', required=True, type=Path)
    parser.add_argument('--engine')
    args = parser.parse_args()
    checkout, deps, reduced, output = (
        path.resolve() for path in (args.checkout, args.release_deps, args.reduced_source, args.output)
    )
    template, baseline = derive_template(checkout, args.writer_harness.resolve(), args.baseline.resolve())
    common = baseline['COMMON']
    files = common['release_libraries'](deps, args.engine)
    files['arrayvec'], = deps.glob('libarrayvec-*.rlib')
    common['build_probe'].__globals__['RUSTC'] += ['--cfg', 'feature="canonical-native-program"']
    output.mkdir(exist_ok=True)
    assert common['digest'](reduced) == baseline['LITERAL']['REDUCED_DIGEST']
    executable, imports = common['build_probe'](
        checkout, output, deps, files, name='reduced-entry-probe', template=template,
    )
    writer = runpy.run_path(str(args.writer_harness.resolve()))
    planner = writer['NESTED'] / 'mod.rs'
    imports[str(planner)] = common['digest'](checkout / planner)
    cases = cases_for(reduced, output)
    results = {case.name: common['proofs'](executable, case) for case in cases}
    verify(results, reduced.name, writer['evaluate'])
    (output / 'reduced-entry.json').write_text(json.dumps({
        'sources': {case.name: common['digest'](case) for case in cases},
        'compiler_modules': imports,
        'release_dependencies': {path.name: common['digest'](path) for path in files.values()},
        'results': results,
    }, indent=2) + '\n')
    print('Reduced stored/literal source and decoded plans passed three positives and six rejections.')


if __name__ == '__main__':
    main()
