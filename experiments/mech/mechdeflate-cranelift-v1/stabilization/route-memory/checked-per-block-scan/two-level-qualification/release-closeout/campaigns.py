"""Validate the complete schedule before handing recomputed rows to the retained scorers."""
import gzip
import itertools
import math
import platform
import statistics as stats
import sys
import tempfile
from checks import LIB, bindings
from references import INPUTS, ORACLE, level6, level12
from support import (MEASURE, TOKEN, Path, blob, checked, inventory, loads, module, positive, read,
                     require, same, sha)


def times(values, order):
    same(list(values), list(order), 'actor order')
    for n in values.values():
        positive(n)


def batches(blocks, orders):
    same(len(blocks),len(orders),'block count')
    for block, order in zip(blocks,orders,strict=True):
        same(block['order'],list(order),'slot permutation')
        times(block['ns'], order)


def l6_row(row, i, case, reverse, direction):
    actors = ['mech','libdeflate']
    if reverse != (direction=='reverse'):
        actors.reverse()
    orders = list(itertools.permutations(actors))
    if i % 2:
        orders.reverse()
    n = min(512,max(1,262144//max(1,case['input_bytes'])))
    same(row['calls_per_block'],n,'batch size')
    times(row['warmup_ns'], orders[0])
    blocks = row['blocks']
    batches(blocks,orders)
    medians = {a:stats.median(b['ns'][a] for b in blocks)/n for a in actors}
    ratios = {a:stats.geometric_mean(b['ns'][a]/b['ns']['libdeflate'] for b in blocks) for a in actors}
    same(row['median_ns_per_call'],medians,'medians')
    same(row['paired_time_over_libdeflate'],ratios,'paired ratios')
    return dict(row,median_ns_per_call=medians,paired_time_over_libdeflate=ratios)


def level6_result(p, smoke=False):
    folder = p.run/('level6-smoke' if smoke else 'level6-full')
    workers = p.run/'public-drivers'
    cases, oracle = level6(p.level6,p.corpus)
    files = {'mech':workers/'level6-actor','libdeflate':p.level6/'inputs/actors/libdeflate',
             'harness':MEASURE,'fixture_inventory':p.level6/'fixtures.json',
             'corpus_manifest':p.level6/'silesia/corpus.json','archive':p.relocated/LIB,
             'actor_link_map':workers/'level6-link-map.txt','actor_binding':workers/'level6-binding.json',
             'frozen_streams':TOKEN/'verified.json'}
    plan = read(folder/'plan.json')
    same(plan['file_sha256'],{k:sha(v) for k,v in files.items()},'L6 campaign pins')
    same(plan['level'],6,'level')
    same(plan['cycles'],1,'cycles')
    same(plan['sessions'],0 if smoke else 21,'session count')
    same(plan['platform'],platform.platform(),'platform')
    same((folder/'empty-prefix').read_bytes(),b'','Silesia prefix')
    schedule = [dict(session=i+1,suites=['fixtures','silesia'][::-1 if i&1 else 1],
                     orders=['forward','reverse'][::-1 if i&2 else 1],reverse_slots=bool(i&4))
                for i in range(0 if smoke else 21)]
    same(plan['schedule'],schedule,'L6 plan')
    paths = [folder/f"session-{step['session']:02}.jsonl.gz" for step in schedule]
    same(sorted(folder.glob('session-*')),paths,'L6 sessions')
    verified = read(folder/'verified.json')
    if smoke:
        observed = read(folder/'smoke.json')
        for suite,key in [('fixtures','seven-stored-prefix'),('silesia','xml')]:
            same(verified[suite],{key:oracle[suite][key]},'smoke oracle')
            same(observed[suite]['case'],key,'smoke case')
            case, = [row for row in cases[suite] if row['name']==key]
            l6_row(observed[suite]['observation'],0,case,False,'forward')
        return
    same(verified,oracle,'frozen streams')
    completed, previous = [], 0
    for path,step in zip(paths,schedule,strict=True):
        rows = [loads(line) for line in gzip.decompress(path.read_bytes()).splitlines()]
        same(len(rows),188,'L6 rows')
        same(rows[0]['schedule'],step,'session header')
        start, elapsed = rows[0]['start_epoch'], rows[-1]['elapsed_seconds']
        positive(start)
        positive(elapsed)
        require(start >= previous-0.01, 'session overlap')
        previous = start+elapsed
        session = {}
        entries = iter(rows[1:-1])
        for suite in step['suites']:
            session[suite] = {}
            for order in step['orders']:
                results = session[suite][order] = {}
                sequence = list(enumerate(cases[suite]))
                if order=='reverse':
                    sequence.reverse()
                for i,case in sequence:
                    entry = next(entries)
                    same([entry[k] for k in ('suite','order','case')],[suite,order,case['name']],'L6 case order')
                    results[case['name']] = l6_row(entry['row'],i,case,step['reverse_slots'],order)
        completed.append(session)
    with tempfile.TemporaryDirectory() as d:
        module(TOKEN/'confirm.py')['summarize'](Path(d),oracle,completed)
        computed = read(Path(d)/'summary.json')
    same(read(folder/'summary.json'),computed,'L6 summary')
    failed = []
    for suite,summary in computed['results'].items():
        for name,case in summary['cases'].items():
            for order,score in case['orders'].items():
                if score['confidence_95_simultaneous'][1] >= 1:
                    failed.append(dict(suite=suite,case=name,order=order,score=score,
                                       sessions=[x[suite][order][name]['paired_time_over_libdeflate']['mech']
                                                 for x in completed]))
    return dict(passed=not failed,failed=failed,coverage=computed['simultaneous_coverage_lower_bound'],
                rank=computed['simultaneous_rank'],orders=3906,
                counts={k:v['counts'] for k,v in computed['results'].items()})


def observation(v, actor, case, oracle, sample, public, invalid):
    name = case['name']
    same(v['case'],name,'observation case')
    same(v['sample'],sample,'sample index')
    # Preserve every sample. A zero tick invalidates the release even if
    # all block means are positive. Finish the fixed scorer for diagnosis.
    if type(v['seconds']) in (int,float) and v['seconds']==0:
        key = name + '/' + actor
        problem = invalid.setdefault(key,dict(count=0,first_sample=sample))
        problem['count'] += 1
    else:
        positive(v['seconds'])
    # The Objective-C public worker serializes these two flags as integers.
    warmup = sample == 0
    same(v['warmup'],int(warmup) if actor == public else warmup,'warmup flag')
    same(v['profile'],0 if actor == public else False,'profile')
    for k in ('independent_inflation','input_alias_unchanged','borrowed_output_alias_unchanged'):
        same(v[k],True,k)
    for k in ('input_bytes','prefix_bytes'):
        same(v[k],case[k],k)
    if actor == 'libdeflate':
        same((v['level'],v['version'],v['reference_capacity']),(12,'1.26',case['capacity']),'libdeflate')
        for k in ('output_sha256','capacity','raw_bytes','matches_reference_bytes'):
            same(v[k],oracle[k],k)
    else:
        same(v['exact_reference'],True,'exact reference')
        same((v['raw_bytes'],v['capacity']),(case['raw_bytes'],case['capacity']),'initialized output')
        if actor == public:
            same(v['boundary'],'one public mechdeflate_invoke_v1 call with prepared borrowed arguments','timer')
    return v['seconds']


def fixture_score(packet,actors,case,oracle,i,index,collector,log_ratio,invalid):
    folder = packet/case['name']
    warm = read(folder/'warmups.json')
    same(list(warm),actors[::-1] if i%2 else actors,'warmup order')
    for actor,w in warm.items():
        positive(w['calls'])
        positive(w['seconds'])
        require(type(w['calls']) is int and w['seconds']>=0.2,'fixture warmup')
        observation(w['observation'],actor,case,oracle,0,index['archive'],invalid)
    n = 512 if case['name'] in ('empty','one-stored','seven-stored-prefix') else (64 if case['input_bytes']<=1024 else 1)
    orders = list(itertools.permutations(actors))*2
    offset = i % len(orders)
    blocks = read(folder/'observations.json.gz')
    same(len(blocks),48,'fixture blocks')
    durations = {a:[] for a in actors}
    for block,order in zip(blocks,orders[offset:]+orders[:offset],strict=True):
        same(block['order'],list(order),'fixture permutation')
        same(list(block['observations']),list(order),'fixture actor slots')
        means = {}
        for actor,values in block['observations'].items():
            same(len(values),n,'calls in permutation')
            samples = durations[actor]
            for v in values:
                samples.append(observation(v,actor,case,oracle,len(samples)+1,index['archive'],invalid))
            means[actor] = stats.mean(samples[-n:])
        times(means,order)
        same(block['means'],means,'fixture means')
        block['means'] = means
    medians = {k:stats.median(v) for k,v in durations.items()}
    times(medians,actors)
    def relative(to):
        return {a:math.exp(stats.mean(math.log(b['means'][a]/b['means'][to]) for b in blocks)) for a in actors}
    summary = dict(case=case['name'],input_bytes=case['input_bytes'],reference_raw_bytes=case['raw_bytes'],
                   libdeflate_raw_bytes=oracle['raw_bytes'],reference_capacity=case['capacity'],
                   libdeflate_capacity=oracle['capacity'],libdeflate_same_bytes=oracle['matches_reference_bytes'],
                   raw_stream_sha256=oracle['output_sha256'], median_seconds=medians, paired_x_roc=relative('roc'),
                   paired_x_libdeflate=relative('libdeflate'),timed_calls=n*48*4)
    return summary, collector['score'](blocks,'means',index,log_ratio,
                                       {role:medians[index[role]]*1e9 for role in collector['ROLES']})


def fixture_leg(p, folder, direction, pair, workers, fixtures, oracle, source, pins, code, log_ratio, smoke, invalid):
    names = {'control':'mech-control','candidate':'mech-experiment'}
    actors = [*names.values(),'roc','libdeflate']
    if direction=='reverse':
        actors.reverse()
    index = {role:names[slot] for slot,role in pair.items()} | {'libdeflate':'libdeflate'}
    packet = folder/'fixtures'
    same(read(packet/'worker-startup.json'),actors,'worker startup')
    expected = code['controller_program'](source,p.fixtures,index['archive'],smoke)
    same((folder/'controller.py').read_text(),expected,'controller')
    cmd = [sys.executable,'-B',str(folder/'controller.py'),str(packet)]
    active = dict(pins['actors'])
    for slot,actor in names.items():
        worker = workers[pair[slot]]
        cmd.append(str(worker))
        active[actor] = dict(command=list(map(str,[worker/'mech-worker',worker/'metadata.json',
                                                  p.fixtures/'fixtures.json'])),
                             binary_sha256=sha(worker/'mech-worker'),metadata_sha256=sha(worker/'metadata.json'))
        end = ('public_result_and_context_released=1' if pair[slot]=='archive'
               else 'private_payload_bytes=0 live_owner_records=0')
        require((packet/(actor+'.stderr')).read_text().endswith('CLEANUP '+end+'\n'),'worker cleanup')
    for actor,end in [('roc','reference_input_and_output_roots_released=1'),
                      ('libdeflate','libdeflate_compressor_and_output_released=1')]:
        require((packet/(actor+'.stderr')).read_text().endswith('CLEANUP '+end+'\n'),'peer cleanup')
    if direction=='reverse':
        cmd.append(direction)
    same(read(folder/'fixture-command.json'),dict(command=cmd,sha256=blob(expected.encode())),'fixture command')
    same(read(packet/'pins.json'),dict(pins,actors=active),'leg worker pins')
    sequence = list(enumerate(fixtures))
    if direction=='reverse':
        sequence.reverse()
    if smoke:
        sequence = [(i,r) for i,r in sequence if r['name']=='seven-stored-prefix']
    same({d.name for d in packet.iterdir() if d.is_dir()},{r['name'] for _,r in sequence},'fixture folders')
    summary, scores = [], {}
    for i,case in sequence:
        name = case['name']
        row,scores[name] = fixture_score(packet,actors,case,oracle[name],i,index,code,log_ratio,invalid)
        summary.append(row)
    same(read(packet/'summary.json'),summary,'fixture summary')
    calls = sum(r['timed_calls'] for r in summary)
    same(calls,98304 if smoke else 491328,'fixture call count')
    same(read(packet/'complete.json'),dict(cases=len(summary),balanced_blocks_per_case=48,timed_calls=calls,
         reference_capacity_matches=sum(r['reference_capacity']==r['libdeflate_capacity'] for r in summary),
         libdeflate_exact_bytes_cases=sum(r['libdeflate_same_bytes'] for r in summary),
         fresh_compression_all_cases=True,all_outputs_independently_inflated=True,
         all_input_and_output_aliases_preserved=True),'fixture completion')
    return scores


def silesia_leg(folder, direction, pair, workers, cases, oracle, code, log_ratio, smoke):
    slots = {slot:workers[role] for slot,role in pair.items()} | {'libdeflate':workers['libdeflate']}
    index = {role:slot for slot,role in pair.items()} | {'libdeflate':'libdeflate'}
    order = list(slots)
    names = ['xml'] if smoke else list(cases)
    if direction=='reverse':
        order.reverse()
        names.reverse()
    same(read(folder/'silesia-binding.json'),dict(slots=slots,order=order),'Silesia binding')
    verified = read(folder/'independent-inflation.json')
    same(list(verified),names,'Silesia traversal')
    raw = folder/'silesia-observations'
    same(sorted(raw.iterdir()),sorted(raw/(n+'.json') for n in names),'Silesia cases')
    scores = {}
    for name in names:
        same(verified[name],dict.fromkeys(order,oracle[name]['libdeflate']),'Silesia inflation')
        row = read(raw/(name+'.json'))
        times(row['warmup_ns'],order)
        blocks = row['blocks']
        batches(blocks,list(itertools.permutations(order)))
        durations = {k:stats.median(b['ns'][index[k]] for b in blocks) for k in code['ROLES']}
        scores[name] = code['score'](blocks,'ns',index,log_ratio,durations)
    return scores


def level12_result(p, smoke=False):
    from campaign_stats import paired_log
    folder = p.run/('level12-smoke' if smoke else 'level12-full')
    binding = bindings(p)['12']
    path = p.run/'public-drivers/level12-binding.json'
    code,prior,control,inputs,oracle,helpers,refs,source,stream_pin,pins = level12(
        p.fixtures,p.historical,p.corpus,p.run/'F')
    archive = folder/'archive-fixture'
    same((archive/'mech-worker').resolve(strict=True),Path(binding['fixture_worker']['path']),'fixture worker')
    same((archive/'metadata.json').resolve(strict=True),path,'fixture metadata')
    fixture_workers = {'F':Path(control['81']['path']).parent,'archive':archive}
    peer = prior['libdeflate']['silesia']
    workers = dict(F=control['silesia'],archive=binding['silesia_worker'],
                   libdeflate={k:peer[k] for k in ('path','sha256')})
    plan = prior['schedule']
    if smoke:
        plan = {'session-1':plan['session-1'][:1]}
    record = read(folder/'inputs.json')
    host = record['host']
    same((host['qualification_host'],host['model'],host['cpu']),('M1',prior['host']['model'],'Apple M1'),'M1')
    same(record,dict(archive_binding=binding,archive_binding_sha256=sha(path),
         recorded_inputs_sha256=INPUTS,control=control,tools=helpers,collector_sha256=sha(Path(code['__file__'])),
         controller_base_sha256=blob(source.encode()),fixture_stage=str(p.fixtures),fixture_cases=refs,
         fixture_oracle_sha256=stream_pin,fixture_peers=pins,silesia_actors=workers,silesia_inputs=inputs,
         silesia_oracle_sha256=ORACLE,corpus=str(p.corpus),schedule=plan,host=host,smoke=smoke),'Level 12 inputs')
    fixtures = read(p.fixtures/'fixtures.json')
    reference = inventory(read(p.fixtures/'pinned-peers/libdeflate-output-oracle.json'),'case',81)
    same(sorted(d.name for d in folder.glob('session-*')),sorted(plan),'L12 sessions')
    legs = []
    zero_ticks = {}
    last = ''
    for session,steps in plan.items():
        root = folder/session
        same(sorted(root.iterdir()),sorted(root/(s['order']+'-'+s['leg']) for s in steps),'legs')
        for step in steps:
            direction = step['order']
            run = root/(direction+'-'+step['leg'])
            pair = {slot:('F' if role=='previous' else 'archive') for slot,role in step['slots'].items()}
            start = read(run/'started.json')
            done = read(run/'completed.json')
            same(start,dict(step,actor_roles=pair,start_utc=start['start_utc']),'L12 mapping')
            require(last <= start['start_utc'] < done['end_utc'],'leg chronology')
            last = done['end_utc']
            invalid = {}
            suites = dict(fixtures=fixture_leg(p,run,direction,pair,fixture_workers,fixtures,
                          reference,source,pins,code,paired_log,smoke,invalid),
                          silesia=silesia_leg(run,direction,pair,workers,inputs,oracle,code,paired_log,smoke))
            if invalid:
                zero_ticks[str(run.relative_to(folder))] = invalid
            computed = dict(start,end_utc=last,session=session,cases=suites)
            same(done,computed,'L12 leg')
            legs.append(computed)
    report = code['summarize'](legs,smoke) | {'inputs_sha256':sha(folder/'inputs.json')}
    same(read(folder/'summary.json'),report,'L12 summary')
    failed, counts = [], {}
    for suite,results in report['results'].items():
        for session in plan:
            for direction in (['forward'] if smoke else ['forward','reverse']):
                item = results[session][direction]
                counts[f'{suite}/{session}/{direction}'] = item['comparisons']['archive/libdeflate']
                for name,case in item['cases'].items():
                    if case['change_percent']['archive/libdeflate'] >= 0:
                        failed.append(dict(suite=suite,session=session,order=direction,case=name,result=case))
    same(report['performance_passed'],not smoke and not failed,'pooled-slot verdict')
    return dict(passed=report['performance_passed'],failed=failed,counts=counts,zero_ticks=zero_ticks,
                individual_nonwins=sum(r['actor']=='archive' for r in report['individual_leg_losses_and_ties']))
