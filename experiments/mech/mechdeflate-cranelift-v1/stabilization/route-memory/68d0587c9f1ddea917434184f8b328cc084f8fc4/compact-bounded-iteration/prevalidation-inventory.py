"""Reduce the four read-only snapshots from the fixed-limit encoder test."""
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path

def components(edges, entry):
    reverse = [[] for _ in edges]
    for source, targets in enumerate(edges):
        for target in targets:
            reverse[target].append(source)
    seen, order = set(), []
    stack = [(entry, False)]
    while stack:
        node, done = stack.pop()
        if done:
            order.append(node)
        elif node not in seen:
            seen.add(node)
            stack.append((node, True))
            stack.extend((target, False) for target in edges[node])
    pieces, visited = [], set()
    for root in reversed(order):
        if root in visited:
            continue
        piece, stack = [], [root]
        while stack:
            node = stack.pop()
            if node not in seen or node in visited:
                continue
            visited.add(node)
            piece.append(node)
            stack.extend(reverse[node])
        pieces.append(sorted(piece))
    return seen, pieces

def describe(data, schema_support):
    blocks, loops = data['blocks'], data['iterations']
    assert len(schema_support)==len(data['values']) and all(type(v) is bool for v in schema_support)
    edges = [[n for n in b['successors'] if n is not None] for b in blocks]
    seen, scc = components(edges, data['entry'])
    cyclic = [nodes for nodes in scc if len(nodes)>1 or nodes[0] in edges[nodes[0]]]
    cycle_for = {node: group for group,nodes in enumerate(cyclic) for node in nodes}
    live_loops = {index for index,loop in enumerate(loops) if loop['header'] in seen}
    counts, reps = Counter(), {}
    for site in sorted(seen):
        block=blocks[site]
        family=block['action'].split('(',1)[0]
        counts[family]+=1
        reps.setdefault(family, {'site':site, 'origin':block['origin'], 'canonical_action':block['action']})
    observed=set(data['inputs']) | set(data['outputs'])
    layouts, examples, errors = Counter(), {}, []
    support_counts, unsupported_examples = {}, {}
    for value,item in enumerate(data['values']):
        definitions=item['producer_sites']
        if 'Err' in definitions:
            errors.append({'value':value, 'source':'producer sites', 'reason':definitions['Err']})
        producing=sorted({s for s in definitions.get('Ok',[]) if s in seen})
        if producing:
            observed.add(value)
        first_read=None
        uses=item['read_roles']
        if 'Err' in uses:
            errors.append({'value':value, 'reason':uses['Err']})
        for text in uses.get('Ok',[]):
            role,number=re.fullmatch(r'(\w+)\((\d+)\)',text).groups()
            number=int(number)
            if ((role in ('Action','Terminator') and number in seen) or
                (role in ('LoopSeed','LoopNext','LoopReturned','CollectionSource') and number in live_loops) or
                role in ('Output','Effect')):
                observed.add(value)
                if role in ('Action','Terminator') and first_read is None:
                    first_read=number
        if value not in observed:
            continue
        body=item['layout']
        if isinstance(body,str):
            family=body
        else:
            family,detail=next(iter(body.items()))
            if family in ('UnsignedInteger','SignedInteger','FloatingPoint'):
                family=f'{family}({detail})'
            elif family=='Matrix':
                family=f"Matrix({json.dumps(detail['element'],sort_keys=True,separators=(',',':'))})"
        layouts[family]+=1
        at=producing[0] if producing else first_read
        source=({'site':at,'origin':blocks[at]['origin'],
                 'role':'producer' if producing else 'reader'} if at is not None
                else {'public_input':value in data['inputs'], 'public_output':value in data['outputs']})
        example={'value':value,'layout':body,'representative_origin':source}
        examples.setdefault(family,example)
        state='supported' if schema_support[value] else 'unsupported'
        support_counts.setdefault(family,Counter())[state]+=1
        if state=='unsupported':unsupported_examples.setdefault(family,example)
    reason='current-visit definition table refused before canonical rewrites or checked admission'
    rows=[]
    for ix in sorted(live_loops):
        loop=loops[ix]
        depth=0
        parent=loop['parent']
        ancestors=set()
        while parent is not None:
            assert parent not in ancestors
            ancestors.add(parent);depth+=1;parent=loops[parent]['parent']
        event=[loop['latch'],loop['header']]
        if loop['kind']=='Tail':
            obligations=['establish the source recurrence, invariant extent and exit for the final Tail']
        elif loop['kind']=='Collection':
            obligations=['establish the generator extent and a bound for the final collection traversal']
        else:
            obligations=['establish a bound for the final counted iteration']
        if depth:obligations.append('compose the bound with each enclosing iteration')
        rows.append(dict(loop, iteration=ix, depth=depth, declared_backedge=event,
                         present_edge=event[1] in edges[event[0]],
                         cyclic_scc=cycle_for.get(loop['header']),
                         bound_proof={'status':'not assessed','dependency':reason,'outstanding_obligations':obligations}))
    return {
        'stage':data['stage'],'fixed_definition_table_limit':data['fixed_definition_table_limit'],
        'scope':'candidate graph at the real refusal, before canonical rewrite and successful current-visit validation',
        'total_candidate_blocks':len(blocks),'reachable_candidate_blocks':len(seen),
        'reachable_scc_count':len(scc),'cyclic_scc':[{'ordinal':k,'block_count':len(c),'first_block':c[0]} for k,c in enumerate(cyclic)],
        'reachable_candidate_operation_families':{k:{'sites':v,'representative':reps[k]} for k,v in sorted(counts.items())},
        'reachable_candidate_values':len(observed),'value_read_errors':errors,
        'layout_coverage':'reachable definitions and all known reads' if not errors else 'definitions and ports plus successful read-role observations',
        'reachable_candidate_layouts':{k:{'values':v,'schema_support':dict(support_counts[k]),'representative':examples[k]}
                                       for k,v in sorted(layouts.items())},
        'unsupported_candidate_layout_families':unsupported_examples,
        'schema_support_scope':'real checked bounded-layout predicate applied to pre-validation value schemas; final compact recipes depend on validation',
        'loops':rows,'reachable_loop_kinds':dict(sorted(Counter(l['kind'] for l in rows).items())),
        'nested_loop_count':sum(l['depth']>0 for l in rows),'maximum_loop_depth':max((l['depth'] for l in rows),default=0),
        'generated_work_and_helpers':{'status':'not assessed','dependency':'checked source admission and native selection'}
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshots',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with args.snapshots.with_suffix('.layout.ndjson').open('rb') as inp:
        masks=[row for row in inp]
    assert len(masks)==2 and masks[0]==masks[1]
    support=json.loads(masks[0])
    with args.snapshots.open('rb') as inp:
        reference=None;raw_hashes=[]
        for raw in inp:
            raw_hashes.append(hashlib.sha256(raw).hexdigest())
            summary=describe(json.loads(raw), support)
            if reference is None:reference=summary
            else:assert summary==reference
    assert len(raw_hashes)==4 and len(set(raw_hashes))==1
    reference['matching_observations']=['source checked entry','source typed refusal','decoded checked entry','decoded typed refusal']
    reference['raw_observation_sha256']=raw_hashes[0]
    reference['source_and_decoded_layout_classification_sha256']=hashlib.sha256(masks[0]).hexdigest()
    args.output.write_text(json.dumps(reference,sort_keys=True,indent=2)+'\n')
    print('identical fixed-limit observations:',*raw_hashes)
    print('candidate blocks:',reference['total_candidate_blocks'],'reachable:',reference['reachable_candidate_blocks'],'loops:',reference['reachable_loop_kinds'])

if __name__=='__main__':
    main()
