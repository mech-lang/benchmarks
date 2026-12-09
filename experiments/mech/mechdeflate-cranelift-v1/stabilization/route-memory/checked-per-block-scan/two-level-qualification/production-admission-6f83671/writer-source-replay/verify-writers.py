#!/usr/bin/env python3
"""Verify typed Level 6 writer facts in source and decoded native programs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PROGRAM = Path('hosts/gpu/src/native_artifact/program')
NESTED = PROGRAM / 'compact/checked_entry/nested_table'


def probe_source(baseline, checkout):
    source = baseline['terminal_probe']()
    inc = '$MECH/' + str(PROGRAM)
    rows = (checkout / PROGRAM / 'compact/checked_entry/production_entry.rs').read_text()
    structs = rows[rows.index('pub(super) struct RowVersion'):rows.index('#[derive(Clone, Copy, Serialize)]')]
    source = source.replace('        U8,\n        U16Row,', '        U8 = 5,\n        U16Row,', 1)
    source = source.replace('        pub mod checked_entry {', f'''        pub mod checked_entry {{
            mod production_entry {{
                use crate::native_artifact::CompactPortKind as Kind;
                use crate::native_artifact::program::compact_invocation::production_work::Expr;
                use mech_engine::native_artifact::NativeMatchValue as Value;
                use serde::Serialize;
                #[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
                {structs}
            }}''')
    source = source.replace('        pub mod compact_invocation {', f'''        pub mod compact_invocation {{
            #[path = "{inc}/compact_invocation/production_work.rs"]
            pub mod production_work;
            pub struct CompactContract<'a>(&'a [u8]);
            pub struct Port {{ pub kind: crate::native_artifact::CompactPortKind }}
            impl Port {{ pub fn admits_row(&self) -> bool {{ true }} }}
            impl CompactContract<'_> {{
                pub fn input_count(&self) -> usize {{ 0 }}
                pub fn uses_heap(&self) -> bool {{ false }}
                pub fn fixed_work(&self) -> u64 {{ 0 }}
                pub fn input(&self, _: usize) -> Option<Port> {{ None }}
            }}
            mod contract {{
                pub const HEADER: usize = 0;
                pub fn word(_: &[u8], _: usize) -> u64 {{ 0 }}
                pub fn wrapper_work(_: u64, _: bool) -> Option<u64> {{ None }}
            }}''')
    modules = ''.join(f'\n                #[path = "$MECH/{NESTED}/{name}.rs"]\n                mod {name};' for name in ('writer_resources', 'match_blocks'))
    source = source.replace('                mod literal_terminal;', '                mod literal_terminal;' + modules)
    return source.replace('                    serde_json::json!({', '''                    let mut dag = crate::native_artifact::program::compact_invocation::production_work::WorkDag::default();
                    let writer_resources = prefixes.iter().map(|(&outer, prefix)| (outer, writer_resources::derive_literal(&shape, &mut dag, outer, prefix, &stored, &quads, &terminals, &header_lengths, &items))).collect::<BTreeMap<_,_>>();
                    let standalone: Vec<Result<writer_resources::standalone::StandaloneStored, Missing>> = writer_resources.values().filter_map(|resource| match &resource.as_ref().ok()?.publication {
                        writer_resources::LiteralPublication::SharedFlush { other_returns, .. } => Some(other_returns),
                        _ => None,
                    }).flatten().map(|returned| writer_resources::standalone::derive_standalone(&shape, &mut dag, returned)).collect::<Vec<_>>();
                    let match_blocks = match_blocks::derive(&shape, &mut dag);
                    let match_output = match_blocks.iter().filter_map(|(&id, data)| {
                        let geometry = data.as_ref().ok()?;
                        Some((id, match_blocks::output::derive(&shape, &mut dag, geometry, &header_lengths)))
                    }).collect::<BTreeMap<_,_>>();
                    let publication = match (writer_resources.values().next(), match_output.values().next(), standalone.first()) {
                        (Some(Ok(literal)), Some(Ok(matched)), Some(Ok(stored))) => Some(writer_resources::join_publication(&shape, &mut dag, literal, matched, stored)),
                        _ => None,
                    };
                    serde_json::json!({"publication": publication, "writer_resources": writer_resources, "work_dag": dag.records(), "match_blocks": match_blocks, "match_output": match_output, "standalone_stored": standalone,''')


def evaluate(records, inputs):
    values = []
    for op, a, b in records:
        left = values[a] if op >= 2 else a
        right = values[b] if 2 <= op <= 5 else b
        table = (
            lambda: left,
            lambda: inputs[left],
            lambda: left + right,
            lambda: left * right,
            lambda: min(left, right),
            lambda: max(left, right),
            lambda: left // right,
            lambda: max(0, left - right),
        )
        values.append(table[op]())
    return values


def positive(record, frozen):
    outer = '17' if frozen else '0'
    literal = record['writer_resources'][outer]['Ok']
    effects = {effect['site']: effect for effect in literal['effects']}
    assert len(effects) == (33 if frozen else 24), effects
    assert len(literal['scopes']) == (6 if frozen else 4), literal['scopes']
    assert literal['initial']['extent']['exact'] is not None
    assert literal['initial']['extent']['reservation'] is not None
    assert literal['carried']['extent']['exact'] is None
    assert literal['carried']['extent']['minimum'] == 0
    assert literal['carried']['extent']['reservation'] is None
    scope = {scope['source']: scope for scope in literal['scopes']}
    quad, token = (60, 59) if frozen else (9, 8)
    assert scope[quad]['domain'] == scope[token]['domain'] == 'WholeCall'
    for n, p in [(0, 33), (1, 0), (4096, 7), (4097, 12), (8193, 8), (131073, 2)]:
        values = evaluate(record['work_dag'], [n, p])
        blocks = 1 + max(0, n - 1) // 4096
        assert values[literal['blocks']] == blocks
        assert values[literal['extent']['upper']] == p + 2*n + (597 if frozen else 22)*blocks
        assert values[scope[quad]['active']] == n//4
        assert values[scope[quad]['terminal']] == values[scope[token]['terminal']] == blocks
        assert values[literal['initial']['extent']['exact']] == p
    payload = next(effect for effect in effects.values() if 'AppendSpan' in effect['kind'])
    span = payload['kind']['AppendSpan']['source']
    assert span['row']['row']['at'] == payload['site']
    assert span['row']['extent']['exact'] == span['whole_call_maximum_bytes']
    assert span['begin'] != span['end']
    assert all(effect['copy_bytes'] == effect['current']['extent']['upper'] for effect in effects.values() if effect['result'] is not None)
    if frozen:
        final = literal['publication']['SharedFlush']
        assert final['final_append']['site'] == 21051
        assert final['returned']['row'] == {'at': 21058, 'value': 1348}
        assert final['other_streams'][0]['frame']['value'] == 3747
        assert final['other_returns'][0]['source']['value'] == 1356
        assert effects[3773]['kind']['AppendSpan']['count'] == 2900
        standalone, = record['standalone_stored']
        standalone = standalone['Ok']
        assert standalone['scope']['source'] == 11
        assert {effect['site'] for effect in standalone['effects']} == {642, 648, 649, 694, 700, 705, 707, 708}
        match = record['match_blocks']['62']['Ok']
        assert [search['header'] for search in match['searches']] == [5509, 5716]
        assert match['stored']['total_chunks'] == 3
        assert match['stored']['span'] == 13267
        assert match['stored']['maximum_header_bytes'] == 18
        assert match['reset']['result']['row'] == {'at': 21035, 'value': 13475}
        sampled = match['sampled_backwards']['101']['Ok']
        assert sampled['latch'] == 7719 and sampled['header'] == 7718 and sampled['write'] == 7818
        assert sampled['forward_range'] == {'minimum_accepted': 4, 'maximum_accepted': 258, 'maximum_distance': 32768, 'word_extension': 102, 'byte_extension': 103}
        assert match['wide']['114']['Ok']['write'] == 10054
        assert all(arm['limit'] for item in match['dense'].values() for arm in item['Ok']['first_match'] + item['Ok']['deferred_match'])
        assert len(match['token_budget']['packing']) == 5
        assert all(certificate['recipe_maximum'] == 129819 and certificate['distance_slot_maximum'] == 29 for certificate in match['token_budget']['packing'].values())
        assert {int(scope): certificate['Ok']['append'] for scope, certificate in match['writers'].items()} == {
            169: 16412, 171: 16790, 174: 17315, 210: 20594, 212: 20972,
        }
        for scope in ('171', '174', '212'):
            facts = match['writers'][scope]['Ok']['ordinary_reads']
            assert [fact['maximum_selector'] for fact in facts] == [286, 318, 289]
            assert facts[2]['initialized'] == 291
        for scope in ('169', '210'):
            assert [fact['initialized'] for fact in match['writers'][scope]['Ok']['coded_reads']] == [259, 30]
        match_output = record['match_output']['62']['Ok']
        assert {stored['scope'] for stored in match_output['stored']} == {135, 164, 205}
        assert {written['scope'] for written in match_output['compressed']} == {169, 171, 174, 210, 212}
        publication = record['publication']['Ok']
        assert publication['optional_byte']['site'] == 21051
        assert publication['returned']['row'] == {'at': 21058, 'value': 1348}
        assert match['wide']['114']['Ok']['seek'] == 115
        assert {scope: item['Ok']['write'] for scope, item in match['dense'].items()} == {'106': 9240, '119': 11455, '127': 12887}
        handoffs = match['parser_paths']['Ok']['alternatives']
        assert [(row['first'], row['last']) for row in handoffs] == [([], None), ([114, 119], 127), ([101], 106)]
        for n in (0, 1, 8192, 8193, 65535, 65536, 131072, 131073):
            values = evaluate(record['work_dag'], [n, 23])
            assert values[standalone['extent']['upper']] == 23+n+6*(1+max(0,n-1)//65535)
            assert values[match['blocks']] == 1+max(0,n-1)//8192
            assert values[match['block_bytes']] == min(131072,n)
            assert values[match['reset']['result']['extent']['exact']] == 0
            assert values[match['token_budget']['whole_call_tokens']] == n // 4
            assert values[match['token_budget']['whole_call_literal_runs']] == n // 4 + 1 + max(0, n-1) // 8192
            match_bound = 23+4*n+597*(1+max(0,n-1)//8192)
            assert values[match_output['initialized']['upper']] == match_bound
            literal_bound = 23+2*n+597*(1+max(0,n-1)//4096)
            stored_bound = 23+n+6*(1+max(0,n-1)//65535)
            assert values[publication['optional_byte']['copy_bytes']] == max(match_bound, literal_bound)
            assert values[publication['returned']['extent']['upper']] == max(1+max(match_bound, literal_bound),stored_bound)
        assert all('CurrentLength' in effects[read]['kind']['Read']['bound'] for read in (3938, 3967, 4049, 4071, 4102))
    else:
        assert literal['publication']['Returned']['result']['row'] == {'at': 748, 'value': 1103}


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Expected one source anchor for {old!r}')
    return source.replace(old, new, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path)
    parser.add_argument('release_deps', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--engine', help='Exact mech_engine rlib basename when the directory has multiple builds')
    parser.add_argument('--baseline', type=Path, default=HERE / 'replay-literal-terminal.py')
    args = parser.parse_args()
    checkout, deps, output, baseline_path = (item.resolve() for item in (args.checkout, args.release_deps, args.output, args.baseline))
    baseline = runpy.run_path(str(baseline_path))
    common = baseline['COMMON']
    files = common['release_libraries'](deps, args.engine)
    files['arrayvec'], = deps.glob('libarrayvec-*.rlib')
    common['build_probe'].__globals__['RUSTC'] += ['--cfg', 'feature="canonical-native-program"']
    output.mkdir()
    probe, imports = common['build_probe'](checkout, output, deps, files, name='writer-composition-probe', template=probe_source(baseline, checkout))
    reduced = output / 'literal-quad-writer-frontier.mec'
    frozen = output / 'frozen-level6.mec'
    python = [sys.executable, '-B']
    subprocess.run(python + [baseline_path.parent / 'reduce-literal-quad-writer.py', checkout, reduced], check=True)
    with frozen.open('wb') as dest:
        subprocess.run(python + [checkout / 'libraries/mechdeflate/assemble-level6.py'], stdout=dest, check=True)
    assert common['digest'](frozen) == baseline['PRECODE']['FROZEN_DIGEST']
    assert common['digest'](reduced) == baseline['LITERAL']['REDUCED_DIGEST']
    modules = ('match_tokens', 'match_lengths', 'match_wide', 'match_dense', 'match_handoff', 'match_dense_limits', 'match_packing', 'match_consumers', 'match_output', 'writer_standalone')
    imports.update({str(NESTED / f'{name}.rs'): common['digest'](checkout / NESTED / f'{name}.rs') for name in modules})
    mutations = output / 'mutations'
    subprocess.run(python + [baseline_path.parent / 'literal-terminal-mutations.py', reduced, mutations], check=True)
    frozen_source = frozen.read_text()
    edits = {
        'alien-final-destination': ('sequence/append(stream.bytes, huff-byte(stream.bitbuf))', 'sequence/append(bytes, huff-byte(stream.bitbuf))'),
        'stale-false-return': ('| false => stream.bytes).', '| false => bytes).'),
        'nonadvancing-boundary': ('next-low := (same? | true => midpoint | false => low)', 'next-low := (same? | true => low | false => low)'),
        'oversized-grid-cut': ('begin + cut * 8192u64', 'begin + cut * 16384u64'),
        'stale-token-reset': ('sequence/clear(block.tokens), fixed, end, indexed', 'sequence/clear(tokens), fixed, end, indexed'),
    }
    token_edits = {
        'overlap-sampled-backward': ('gap := bits/wrapping-sub(position, literal-start)', 'gap := bits/wrapping-sub(position, block-begin)'),
        'wrong-backward-step': ('previous, distance, available - 1u64, found + 1u64', 'previous, distance, available - 2u64, found + 1u64'),
        'short-wide-match': ('bits/and(delta, 4294967295u64) == 0u64', 'bits/and(delta, 16777215u64) == 0u64'),
    }
    parser_edits = {
        'nonadvancing-seek': ('level6-seek-wide(input, next, bits/wrapping-add(position, 1u64), stop)', 'level6-seek-wide(input, next, bits/wrapping-add(position, 0u64), stop)'),
        'wide-defer-offset': ('match-position := (defer? | true => position + 1u64 | false => position)', 'match-position := (defer? | true => position + 2u64 | false => position)'),
        'stale-phase-tokens': ('level6-collect-window(input, step.history, step.tokens, step.covered, step.position, position, block-end, input-length, 15u64', 'level6-collect-window(input, step.history, tokens, step.covered, step.position, position, block-end, input-length, 15u64'),
    }
    writer_edits = {
        'unsafe-dense-width': ('wide := interior || (available >= 8u64)', 'wide := interior || (available >= 7u64)'),
        'oversized-packed-slot': ('bits/or(bits/shift-left-wrap(high, 1u64), fraction)', 'bits/or(bits/shift-left-wrap(high, 2u64), fraction)'),
        'short-coded-length-row': ('level6-length-bits(i, words) | false => 0u32) | i <- 0u64..=258u64]', 'level6-length-bits(i, words) | false => 0u32) | i <- 0u64..=257u64]'),
    }
    for name, (old, new) in (edits | token_edits | parser_edits | writer_edits).items():
        (mutations / f'{name}.mec').write_text(replace_once(frozen_source, old, new))
    marker = 'level6-write-coded-tokens(bytes<[u8]>'
    left = frozen_source.index(marker)
    right = frozen_source.index('\n\n', left)
    stale = replace_once(frozen_source[left:right], 'path-write-flush(step.bytes, step.bitbuf, step.bitcount)', 'path-write-flush(literals.bytes, step.bitbuf, step.bitcount)')
    (mutations / 'stale-coded-terminal.mec').write_text(frozen_source[:left] + stale + frozen_source[right:])
    cases = [reduced, frozen, *sorted(mutations.glob('*.mec'))]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(zip((source.stem for source in cases), pool.map(lambda source: common['proofs'](probe, source), cases)))
    for source in (reduced, frozen):
        positive(results[source.stem]['source'], frozen=source == frozen)
    for name, (old, _) in edits.items():
        result = results[name]['source']
        if 'stream.bytes' in old:
            assert 'Err' in result['writer_resources']['17'], (name, result)
        else:
            assert 'Ok' in result['writer_resources']['17'], (name, result)
            assert not any('Ok' in item for item in result['match_blocks'].values()), (name, list(result['match_blocks']))
    for name in token_edits:
        result = results[name]['source']['match_blocks']['62']['Ok']['sampled_backwards']['101']
        if name == 'short-wide-match':
            assert result['Ok']['forward_range'] is None, name
        else:
            assert 'Err' in result, name
    for name in parser_edits:
        result = results[name]['source']['match_blocks']['62']['Ok']
        assert 'Err' in result['parser_paths'], name
        if name == 'nonadvancing-seek':
            assert 'Err' in result['wide']['114'], name
        elif name == 'wide-defer-offset':
            assert all('Err' in decision for decision in result['dense'].values()), name
    for name in writer_edits.keys() | {'stale-coded-terminal'}:
        result = results[name]['source']
        assert result['publication'] is None, name
        geometry = result['match_blocks']['62']['Ok']
        if name in {'short-coded-length-row', 'stale-coded-terminal'}:
            assert geometry['token_budget'] is not None, name
            assert all('Err' in geometry['writers'][scope] for scope in ('169', '210')), name
            assert all('Ok' in geometry['writers'][scope] for scope in ('171', '174', '212')), name
        else:
            assert geometry['token_budget'] is None, name
    for source in mutations.glob('*.mec'):
        if source.stem not in (edits.keys() | token_edits.keys() | parser_edits.keys() | writer_edits.keys() | {'stale-coded-terminal'}):
            assert not any('Ok' in item for item in results[source.stem]['source']['writer_resources'].values()), source
    (output / 'writer-composition.json').write_text(json.dumps({'sources': {path.name: common['digest'](path) for path in cases}, 'compiler_modules': imports, 'release_dependencies': {path.name: common['digest'](path) for path in files.values()}, 'results': results}, indent=2) + '\n')
    print(f'{len(cases)} cases agree across source and decoded forms')


if __name__ == '__main__':
    main()
