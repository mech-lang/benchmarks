"""Admit source-verified, whole-process Mech AOT cohorts with separate history."""
import collections
import copy
import hashlib
import json
import math
import statistics
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import time_normalization
from qualification.native_policy import check_recipe, required_environment
from qualification.lean_run import CORPUS, FULL, STDIN_BENCHES, sha

from qualification.mech_releases import RELEASES, REPORTS

BASE = RELEASES[0].folder
REVISION = RELEASES[0].revision
REPO = 'https://github.com/mech-lang/benchmarks'
LOGICAL = Path('experiments/source-normalization/v2/qualification.json')
TIMING = 'Fresh Mech AOT executable from process launch through exit, including startup, input, computation, output and shutdown. Offline compilation and verification excluded.'
STDOUT = '3e6c9ef9d26cfe312a4cd8e1b81b3f671b88fbce84de543e8c23c206a942504d'


def load(path):
    return json.loads(path.read_bytes())


def require(ok,message):
    if not ok:
        raise ValueError('Mech AOT: ' + message)


def proof(root,path):
    report = 'observations.json' if Path(path).name in ('observations.json', 'plan.json') else 'runs.json'
    release = REPORTS[str(Path(path).with_name(report))]
    return dict(path=str(path),sha256=sha(root/path),url=f'{REPO}/blob/{release.source_revision}/{path}')


def check_cohort(root, folder, names, *, revision=REVISION, trials=8):
    build, runs = (load(root/folder/path) for path in ('build.json','runs.json'))
    require(build['compiler_revision'] == runs['revision'] == revision, 'wrong compiler')
    require(set(build['programs']) == set(names), 'wrong program set')
    for name, program in build['programs'].items():
        check_recipe(name, program)
    require(build['trials'] == trials and build['frozen_utc'] < runs['started_utc'] and
            build['controller_sha256'] == sha(root/'tools/qualification/mech_aot_run.py'), 'measurement plan')
    require(runs['build_sha256'] == sha(root/folder/'build.json'), 'build hash')
    require(runs['completed'] and runs['language']=='mech' and runs['trials_requested']==trials, 'incomplete run')
    require('Apple M3' in runs['hardware'] and runs['power']=="Now drawing from 'AC Power'"
            and 'lowpowermode0' in ''.join(runs['power_settings'].split('AC Power:')[-1].split()), 'host settings')
    require(runs['input_pins']==dict(large=FULL['fasta'][2],regex='97197f5957a12f8a859ba7edff6d97994daa18afacd77db21fa68c6f2e447e38'), 'FASTA inputs')
    require(runs['corpus_sha256']==sha(CORPUS/'manifest.json'), 'corpus')
    cases={(c['benchmark'],c['case']):c for c in load(CORPUS/'manifest.json')['cases'] if c['benchmark'] in names}
    for row in runs['bounded']:
        key=(row['benchmark'],row['case'])
        require(key in cases and row['passed'] and row['binary_sha256']==build['programs'][key[0]]['binary_sha256'],'bounded check')
        case = cases.pop(key)
        if case['expected_exit'] == 'nonzero':
            require(row['exit'] != 0, 'bounded invalid input')
        else:
            require(row['exit'] == 0 and row['stdout_sha256'] == case['expected']['sha256'], 'bounded output')
    require(not cases, 'missing bounded cases')
    groups={k:[] for k in names}
    require(len(runs['power_samples']) == 2 * len(runs['runs']) and
            all(s['power'] == runs['power'] for s in runs['power_samples']), 'AC power changed during campaign')
    end = datetime.fromisoformat(runs['started_utc'])
    for index,r in enumerate(runs['runs']):
        before,after = runs['power_samples'][2*index:2*index+2]
        require(before['at_utc'] <= r['started_utc'] <= r['finished_utc'] <= after['at_utc'], 'missing power boundary')
        b=r['benchmark']
        binary=build['programs'][b]
        n,length,digest=FULL[b]
        if b=='nbody':
            length,digest=26,STDOUT
        start,stop=map(datetime.fromisoformat,(r['started_utc'],r['finished_utc']))
        require(end <= start < stop <= datetime.fromisoformat(runs['finished_utc']), b+' overlapping sample')
        end=stop
        args=[] if b in STDIN_BENCHES else [str(n)]
        if b=='mandelbrot':
            args.append('8')
        stdin='$INPUT/'+('regex' if b=='regexredux' else 'large') if b in STDIN_BENCHES else '/dev/null'
        require(r['command']==[f'$BUILD/{b}/app',*args] and r['stdin']==stdin, b+' workload')
        require(r['valid'] and r['exit_code']==0 and not r['timed_out'] and not r['stderr']['bytes']
                and r['stdout']==dict(bytes=length,sha256=digest), b+' output')
        require(all(r[k]==binary[k] for k in ('binary_sha256','source_sha256','object_sha256'))
                and r['trial']==len(groups[b])+1 and r['elapsed_seconds']>0 and math.isfinite(r['elapsed_seconds']),b+' run')
        groups[b].append(r)
    for b,rows in groups.items():
        require(len(rows)==trials and all(r['environment']==rows[0]['environment']for r in rows),b+' samples')
    return build,runs,groups


def load_measurements(root, path):
    """Read the recorded build and samples, keeping follow-up controls out of the release."""
    path = Path(path)
    if path.name == 'runs.json':
        return load(root/path.with_name('build.json')), load(root/path)
    release = REPORTS[str(path)]
    build_path = release.folder/'build.json'
    build = load(root/build_path)
    initial = load(root/release.folder/'runs.json')
    plan_path = path.with_name('plan.json')
    plan, report = load(root/plan_path), load(root/path)
    require(report['plan_sha256'] == sha(root/plan_path) and plan['first_sha256'] == sha(root/build_path)
            and set(plan['programs']) == set(release.refinements) and plan['trials'] == release.trials,
            'follow-up identity')
    require(report['power'] == initial['power'] and report['settings'] == initial['power_settings']
            and report['hardware'] == 'Apple M3' and report['hardware'] in initial['hardware'].splitlines()
            and report['corpus_sha256'] == initial['corpus_sha256'],
            'follow-up conditions')
    # The follow-up plan pins the first build for the compiler and runtime.
    # Its own programs and process records supply the new object and timing evidence.
    build['programs'] = plan['programs']
    report.update({key: initial[key] for key in ('revision', 'language', 'system', 'tool_versions', 'input_pins')})
    report['runs'] = [r for r in report['runs'] if r['version'] == 'refined']
    for b, program in build['programs'].items():
        check_recipe(b, program)
        rows = [r for r in report['runs'] if r['benchmark'] == b]
        require([r['trial'] for r in rows] == list(range(1, release.trials+1))
                and all(r['binary_sha256'] == program['binary_sha256'] and r['exit_code'] == 0
                        and not r['timed_out'] and not r['stderr']['bytes']
                        and (r['stdout']['bytes'], r['stdout']['sha256']) == FULL[b][1:]
                        and 0 < r['elapsed_seconds'] < math.inf for r in rows), b+' follow-up samples')
    require(len(report['runs']) == len(release.refinements)*release.trials, 'unexpected follow-up samples')
    return build, report


def bound_authorship(data, row, root=ROOT):
    # Carry through the exact-source attribution when a program is recompiled.
    parent=row.get('source_alias_of')
    if parent:
        old=data['program_inventory'].get(parent) or data['programs'][parent]
        require(old['files']==row['files'], 'incorrect source alias')
        return copy.deepcopy(old['authorship'])
    source,=row['files']
    terms=dict(id='Apache-2.0',url=REPO+'/blob/'+REPORTS[row['report']].source_revision+'/LICENSE',scope='Suite-authored application',evidence='LICENSE')
    return dict(schema='benchmark-authorship.v1',kind='ai-generated',label='AI generated',
                source_sha256=[source],origin_status='suite-authored',origin_gaps=[],
                retained_sources=[dict(source_sha256=source,url=row['source_url'])],
                parent_programs=[],parent_sources=[],sources=[],attribution_notices=[],
                ai=dict(tool='OpenAI Codex',models=[],status='unverified',matched_source_files=[],total_source_files=1,evidence=[]),
                license=dict(status='identified',licenses=[terms],unresolved=[]),evidence=[row['source_report']])


def bound_reproduction(data,row,root=ROOT):
    release = REPORTS[row['report']]
    path = Path(row['report'])
    build, report = load_measurements(root, path)
    folder = release.folder if path.name == 'observations.json' else path.parent
    require(build['compiler_revision'] == report['revision'] == row['compiler_revision'] == release.revision,
            'reproduction compiler mismatch')
    b=row['benchmark']
    program=build['programs'][b]
    cases=[r for r in report['runs'] if r['benchmark']==b]
    require(row['samples']==[r['elapsed_seconds']for r in cases] and row['files']==[program['source_sha256']], b+' recipe')
    evidence=proof(root, folder/'build.json')
    commands=[dict(stage='compiler',command=build['compiler_command'],cwd='$MECH')]
    if program['link'][0]=='rustc':
        commands.append(dict(stage='application_runtime',command=build['application_runtime_command'],cwd='$MECH'))
    commands.extend([dict(stage='emit',command=program['emit'],environment=program['environment'],cwd='$MECH'),
                     dict(stage='link',command=program['link'],cwd='$MECH')])
    proofs = [proof(root, path), evidence]
    if path.name == 'observations.json':
        proofs.extend([proof(root, path.with_name('plan.json')), proof(root, folder/'runs.json')])
        # The three-way runner calls the output directory $REFINED.
        for stage in commands:
            stage['command'] = [s.replace('$BUILD/', '$REFINED/') for s in stage['command']]
    return dict(schema='benchmark-reproduction.v1',source_sha256=row['files'],version_label=release.label,
                versions=[dict(component='Mech',value=release.revision,scope='Compiler revision',evidence=dict(evidence,field='/compiler_revision'))],
                compiler_identity=dict(repository='https://github.com/mech-lang/mech',revision=release.revision,files=build['compiler_files']),
                source_revision=release.source_revision,command=row['command'],build_commands=commands,cwd='$BENCHMARKS',
                environment=row['runtime_environment'],parameters=dict(n=FULL[b][0],workload=(
                    ('FASTA input generated with N' if b in STDIN_BENCHES else 'N')+f" = {FULL[b][0]:,}")),
                input_records=dict(stdin=cases[0]['stdin'],pins=report['input_pins']),dependencies=dict(
                    versions=report['tool_versions'],runtime=build['application_runtime_files'],gmp='6.3.0',
                    build_environment=program['environment']),host=dict(hardware=report['hardware'],os=report['system'],power=report['power']),
                timing_boundary=TIMING,samples=cases,output_validation=row['full_output_validation'],
                recorded_at=cases[0]['started_utc'],binary_sha256=program['binary_sha256'],
                evidence=proofs,status='recorded-recipe',missing=[],
                replay_verified=False,methodology_url=REPO+'/blob/main/docs/methodology.md')


def admit(root, data, bench, release, variant, build, cases):
    b = bench['key']
    folder = release.directory(variant)
    report = release.report(variant, b)
    product = build['programs'][b]
    source, = [s for s in product['emit'] if s.endswith('.mec')]
    require(source.startswith('$BENCHMARKS/'), b+' source path')
    path = source.removeprefix('$BENCHMARKS/')
    raw = (root/path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == product['source_sha256'], b+' source hash')
    entry = data['files'].setdefault(digest, dict(sha256=digest, name=Path(path).name, path=path,
                                                archive_path=path, code=raw.decode()))
    require(entry['code'].encode()==raw, b+' catalog source')
    # A semicolon inside a matrix literal delimits rows of the same expression.
    lines = [s for s in raw.decode().splitlines() if s.strip() and not s.lstrip().startswith('--')]
    loc = len(lines)
    require(loc >= bench['baseline_loc'], b+' requires a new size baseline')
    previous = next((p for p in data['programs'].values() if p['benchmark']==b and p['language']=='mech'
                     and p['files']==[digest]), None)
    if previous:
        require(loc == previous['loc'], b+' source count changed')
    role = dict(role='application', source_path=path, normalized_loc=loc, physical_loc=loc,
                included_in_application_loc=True)
    identity = f'mech-aot-{b}-{release.date}-{variant}'
    key = b+':'+identity
    require(key not in data['programs'] and key not in data['program_inventory'], 'duplicate '+key)
    observations = [r['elapsed_seconds'] for r in cases]
    elapsed = statistics.median(observations)
    count = 'eight' if len(cases) == 8 else str(len(cases))
    evidence = proof(root, report)
    compiler = proof(root, folder/'build.json')
    environment = dict(PATH='/usr/bin:/bin', LC_ALL='C', LANG='C', TZ='UTC', **cases[0].get('environment', {}))
    row = dict(key=key, id=identity, receipt_key=identity, benchmark=b, language='mech', variant=variant,
               seconds=elapsed, samples=observations, timing_sd=statistics.stdev(observations),
               loc=loc, physical_loc=loc, canonical_loc=loc, loc_metric='statement-normalized',
               files=[digest], file_roles={digest:role}, native_observations=len(cases),
               execution_mode='aot', eligible_for_chart=True, source_work_qualified=True, full_workload_qualified=True,
               formatted_loc=None, formatted_x=None, formatted_loc_complete=False, formatted_loc_qualified=False,
               formatted_loc_status='unavailable', report=evidence['path'], report_sha256=evidence['sha256'],
               source_report=str(report.with_name('plan.json')) if b in release.refinements else compiler['path'],
               compiler_revision=release.revision, retained_source_revision=release.source_revision,
               source_url=f'{REPO}/blob/{release.source_revision}/{path}', source_link_label='Exact compiled Mech source',
               source_provenance=previous.get('source_provenance') if previous else 'Suite implementation written with OpenAI Codex.',
               command=cases[0]['command'], cwd='$BENCHMARKS', runtime_environment=environment,
               binary_sha256=product['binary_sha256'], native_object_sha256=product['object_sha256'],
               sample_execution_metadata=cases, timing_boundary=TIMING,
               timing_summary=f'Median of {count} complete processes on Apple M3 with AC power and Low Power Mode off.',
               full_output_validation=dict(all_samples_passed=True, validated_processes=len(cases), evidence=evidence),
               x=loc/bench['baseline_loc'], y=elapsed/bench['baseline_seconds'])
    if required_environment(b):
        row['algorithm'] = dict(required_build_environment=required_environment(b),
            reason='The FASTA build retains floating-point division and comparison for every random letter. '
                   'The runner checks the compiler setting and disassembly before timing.')
    if previous:
        from source_lineage import SOURCE_REVISION as archive_revision
        row['source_alias_of'] = previous['key']
        # Authorship cites the earliest retained copy. The build receipt and
        # source_url independently identify the byte-identical compiler input.
        row['retained_source_revision'] = previous.get('retained_source_revision',archive_revision)
    row['measured_backend'] = dict(key='mech', execution='aot', label=release.label, verified=True,
        evidence=dict(verified=True, report=row['report'], report_sha256=row['report_sha256'], command=row['command'],
                      source_sha256=[digest], runtime_receipt=dict(verified=True, **compiler, report=compiler['path'],
                      report_sha256=compiler['sha256'], field='/compiler_revision', value=release.revision,
                      value_encoding='literal-saved-string')))
    row['authorship'] = bound_authorship(data,row,root)
    row['publication_record'] = copy.deepcopy(row)
    data['program_inventory'][key] = data['programs'][key] = row
    for relative in (path, evidence['path'], compiler['path'], row['source_report']):
        data['archive_paths'][relative] = relative
    return key


def append_catalog(before, root, release=RELEASES[0]):
    from qualification.mech_aot_build import COMPACT, SHORT, source_path
    data = copy.deepcopy(before)
    updated, choices = [], {}
    benches = {b['key']:b for b in data['benchmarks']}
    workloads = {'fast': FULL, 'idiomatic': FULL, 'compact': COMPACT, 'short': SHORT}
    for variant in release.variants:
        folder = release.directory(variant)
        build, _, groups = check_cohort(root, folder, workloads[variant],
                                        revision=release.revision, trials=release.trials)
        if release.refinements:
            # The study checks the two interleaved cohorts, the three-version
            # follow-up, bounded outputs, workload order and process boundaries.
            subprocess.run([sys.executable, str(root/folder/'verify.py')], check=True, stdout=subprocess.DEVNULL)
            followup, observations = load_measurements(root, release.refinement_report)
            for b,program in followup['programs'].items():
                require(all(r['environment'] == {} for r in groups[b]), b+' follow-up environment')
                build['programs'][b] = program
                groups[b] = [r for r in observations['runs'] if r['benchmark']==b]
        for b,cases in groups.items():
            if b in release.refinements:
                expected = folder/'refined'/(b+'.mec')
            else:
                mode = variant if variant in ('compact', 'short') else None
                expected = source_path(release.snapshot,b,mode).relative_to(ROOT)
            require('$BENCHMARKS/'+str(expected) in build['programs'][b]['emit'], b+' workload source')
            key = admit(root, data, benches[b], release, variant, build, cases)
            updated.append(key)
            next(g for g in benches[b]['groups'] if g['language']=='mech')['programs'].append(key)
    pool = data['programs']
    for b,bench in benches.items():
        g = next(g for g in bench['groups'] if g['language']=='mech')
        rows = [pool[k] for k in g['programs'] if pool[k].get('eligible_for_chart',True) and pool[k].get('seconds')]
        old = {kind:g[kind] for kind in ('fast','small')}
        g['fast'] = min(rows,key=lambda p:(p['seconds'],p['loc']))['key']
        g['small'] = min(rows,key=lambda p:(p['loc'],p['seconds']))['key']
        # A shorter program can trade time for LOC. Each ranking must improve
        # its own primary measure, using the other measure only to break ties.
        for kind, axes in [('fast', ('seconds','loc')), ('small', ('loc','seconds'))]:
            current = tuple(pool[g[kind]][axis] for axis in axes)
            prior = tuple(pool[old[kind]][axis] for axis in axes)
            require(current <= prior, b+' '+kind+' regression')
        choices[b] = dict(before=old,after={k:g[k] for k in old})
    ref = next(r for r in data['reference_summary'] if r['lang']=='mech')
    for kind in ('fast','small'):
        ref[kind] = {axis:statistics.geometric_mean(pool[c['after'][kind]][axis] for c in choices.values())
                     for axis in ('x','y')}
    lang = next(l for l in data['languages'] if l['key']=='mech')
    lang['coverage_note'] = 'December 2026 AOT measurements use eight processes per program. Each ranking selects among all qualified measurements, including the earlier programs.'
    if release != RELEASES[0]:
        lang['coverage_note'] = ('December 2026 AOT measurements use 8 or 12 whole processes per program. '
                                 'Rankings retain the fastest qualified median for each workload.')
    data['protocol'][release.protocol] = TIMING
    rebase = time_normalization.apply(data)
    previous = time_normalization.historical_view(data,rebase)
    for section in ('programs','program_inventory','files','archive_paths'):
        require(all(previous[section][k]==v for k,v in before[section].items()), 'changed prior '+section)
    for a,b in zip(previous['benchmarks'],before['benchmarks']):
        require(dict(a,groups=[g for g in a['groups'] if g['language']!='mech']) ==
                dict(b,groups=[g for g in b['groups'] if g['language']!='mech']), 'unrelated workload change')
    require(len(updated) == len(set(updated)) == sum(len(workloads[v]) for v in release.variants)
            and set(choices) == set(FULL), 'incomplete campaign')
    receipt = dict(schema='mech-native-admission.v1', compiler_revision=release.revision, source_revision=release.source_revision,
                   programs=updated, choices=choices, full_samples=sum(len(pool[k]['samples']) for k in updated),
                   time_normalization=rebase)
    return data,receipt


def apply(root=ROOT, release=RELEASES[-1]):
    paths = ['data/benchmarks.json','data/languages.json','data/reproducibility.json','data/authorship-audit.json',str(LOGICAL)]
    originals = {p:(root/p).read_bytes() for p in paths}
    before, languages, reproduction, audit, logical = map(json.loads, originals.values())
    digest = lambda raw:hashlib.sha256(raw).hexdigest()
    require(logical['catalog_sha256']==digest(originals[paths[0]]),'stale source qualification')
    data,receipt = append_catalog(before, root, release)
    meta = languages['languages']['mech']
    meta['displayed_program_count'] = sum(p['language']=='mech' for p in data['programs'].values())
    meta['measurement_basis'].extend(proof(root, path) for v in release.variants for path in release.reports(v))
    from build_reproducibility import build as build_index
    catalog_raw = (json.dumps(data,indent=2,allow_nan=False)+'\n').encode()
    reproduction = build_index(data,catalog_raw=catalog_raw)
    authors = [p['authorship'] for p in {**data['program_inventory'],**data['programs']}.values()]
    audit.update(programs=len(authors), kinds=dict(collections.Counter(a['kind'] for a in authors)),
                 license_status=dict(collections.Counter(a['license']['status'] for a in authors)),
                 ai_status=dict(collections.Counter(a['ai']['status'] for a in authors)),
                 origin_status=dict(collections.Counter(a['origin_status'] for a in authors)))
    def dump(obj,ascii=True,sort=False):
        return (json.dumps(obj,ensure_ascii=ascii,sort_keys=sort,indent=2,allow_nan=False)+'\n').encode()
    outputs = dict(zip(paths,[catalog_raw,dump(languages),dump(reproduction,False),dump(audit)]))
    logical['catalog_sha256'] = digest(outputs[paths[0]])
    outputs[str(LOGICAL)] = dump(logical,False,True)
    receipt.update(before={k:digest(v) for k,v in originals.items()},after={k:digest(v) for k,v in outputs.items()})
    outputs[str(release.folder/'admission.json')] = dump(receipt,False)
    require(all((root/k).read_bytes()==v for k,v in originals.items()),'catalog changed while importing')
    for k,v in outputs.items():
        (root/k).write_bytes(v)
    for b,c in receipt['choices'].items():
        print(b,*[(data['programs'][k]['seconds'],data['programs'][k]['loc']) for k in c['after'].values()])


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',required=True,action='store_true')
    parser.parse_args()
    apply()
