"""Admit verified Futhark 1.0.1 results alongside the older CPU builds."""
import collections
import copy
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from qualification.lean_run import FULL, STDIN_BENCHES, sha
from qualification.import_mech_aot import LOGICAL, TIMING, load, REPO

PACKET = Path('experiments/futhark/1.0.1-m3')
REVISION = '8e3786603f50e3cbd7feefd8dd47564debd61f6f'
INITIAL_REPORTS = {str(PACKET/name) for name in ('fast.json', 'compact.json', 'knucleotide-full.json')}
BATCHED_REPORT = str(PACKET / 'knucleotide-batched.json')
BATCHED_REVISION = '824cd4726718422d35e7efffba8584e848f5e2e6'
REPORTS = INITIAL_REPORTS | {BATCHED_REPORT}
PROTOCOL = 'futhark_1_0_1_m3'
BATCHED_PROTOCOL = 'futhark_1_0_1_batched'
BOUNDARY = TIMING.replace('Mech AOT', 'Futhark AOT')
VERSION = 'Futhark 1.0.1'


def require(ok, message):
    if not ok:
        raise ValueError(f'{VERSION}: {message}')


def proof(root, path):
    revision = BATCHED_REVISION if Path(path).stem == 'knucleotide-batched' else REVISION
    return dict(path=str(path), sha256=sha(root/path), url=f'{REPO}/blob/{revision}/{path}')


def bound_authorship(data, row, root=ROOT):
    # Preserve the original attribution gaps, including the unknown upstream license.
    parent = data['programs'].get(row['parent_program']) or data['program_inventory'][row['parent_program']]
    info = copy.deepcopy(parent['authorship'])
    info['source_sha256'] = row['files']
    info['parent_programs'] = [parent['key']]
    info['parent_sources'] = [dict(label='Earlier Futhark implementation', program_key=parent['key'],
                                  relationship='local predecessor', **parent['authorship']['retained_sources'][0])]
    paths = [PACKET / 'sources' / (row['profile'] + '.fut')]
    paths.extend(Path(row['file_roles'][digest]['source_path']) for digest in row['files'][1:])
    info['retained_sources'] = [
        dict(source_sha256=digest, url=f"{REPO}/blob/{row['retained_source_revision']}/{path}")
        for digest, path in zip(row['files'], paths, strict=True)
    ]
    if row['report'] == BATCHED_REPORT:
        info['evidence'].append(str(PACKET / 'knucleotide-optimization.json'))
        return info
    info['evidence'].append(str(PACKET/'README.md'))
    if parent['files'] != row['files']:
        info['kind'] = 'ai-adapted'
        info['label'] = 'AI adapted · Futhark'
        info['ai'] = dict(tool='OpenAI Codex', models=[], status='unverified', matched_source_files=[],
                          total_source_files=len(row['files']), evidence=[])
    if row['benchmark']=='knucleotide':
        info['evidence'].append(str(PACKET/'dependencies.json'))
        deps=load(root/PACKET/'dependencies.json')
        for name in ('containers','segmented','sorts'):
            base=f'https://github.com/diku-dk/{name}/blob/{deps[name]}'
            license_path=PACKET/'lib/github.com/diku-dk'/name/'LICENSE'
            info['license']['licenses'].append(dict(id='ISC',url=base+'/LICENSE',
                scope=name+' library',evidence=str(license_path)))
            info['sources'].append(dict(label='DIKU '+name,url=base+'/lib/github.com/diku-dk/'+name,
                                       relationship='library dependency'))
    return info


def bound_reproduction(data, row, root=ROOT):
    doc = load(root/row['report'])
    profile = row['profile']
    build = doc['programs'][profile]
    runs = [r for r in doc['runs'] if r['profile']==profile]
    require(row['samples']==[r['elapsed_seconds'] for r in runs] and
            build['source_sha256']==row['files'][0] and build['binary_sha256']==row['binary_sha256'],
            profile+' build and samples')
    evidence = proof(root, row['report'])
    version = doc['compiler'].splitlines()[0].rstrip('.')
    require(version==VERSION, profile+' compiler')
    versions = [dict(component='Futhark', value=version, scope='Compiler', evidence=dict(evidence,field='/compiler')),
                dict(component='Clang', value=doc['clang'].splitlines()[0], scope='Native link',
                     evidence=dict(evidence,field='/clang'))]
    b = row['benchmark']
    return dict(schema='benchmark-reproduction.v1', source_sha256=row['files'], version_label=VERSION,
                versions=versions, compiler_identity=dict(repository='https://github.com/diku-dk/futhark',
                revision=doc['compiler_revision'], sha256=doc['compiler_sha256']),
                source_revision=row['retained_source_revision'], command=row['command'], cwd='$WORK',
                build_commands=[dict(stage='emit',command=build['command'],cwd='$WORK'),
                                dict(stage='link',command=build['link'],cwd='$WORK')],
                environment=row['runtime_environment'], parameters=dict(n=FULL[b][0],workers=doc['workers'],backend=build['command'][1]),
                dependencies=dict(compiler_build=proof(root,PACKET/'README.md'),patch=proof(root,PACKET/'compiler-build.patch'),
                                  packages=load(root/PACKET/'dependencies.json') if b=='knucleotide' else {}),
                input_records=dict(stdin=runs[0]['stdin'],pins=doc['inputs']) if b in STDIN_BENCHES else {},
                host=dict(hardware=doc['hardware'],os=doc['os'],power=doc['power']), timing_boundary=BOUNDARY,
                samples=runs,output_validation=row['full_output_validation'],recorded_at=runs[0]['started_utc'],
                binary_sha256=build['binary_sha256'],evidence=[evidence],status='recorded-recipe',missing=[],
                replay_verified=False,methodology_url=REPO+'/blob/main/docs/methodology.md')


def append_catalog(before, root=ROOT, *, batched=False):
    data=copy.deepcopy(before)
    pool=data['programs']
    selection=load(root/PACKET/'selection.json')
    selection['fannkuchredux-buffered.fut']=selection['fannkuchredux-optimized.fut']
    selection['knucleotide-8.fut']='knucleotide:futhark-knucleotide-optimized'
    benches={b['key']:b for b in data['benchmarks']}
    keys=[]
    reports = [BATCHED_REPORT] if batched else sorted(INITIAL_REPORTS)
    for path in reports:
        report=load(root/path)
        evidence=proof(root,path)
        data['archive_paths'][path]=path
        for profile,build in report['programs'].items():
            b=profile.split('-')[0]
            bench=benches[b]
            sources=[PACKET/'sources'/(profile+'.fut')]
            if b=='knucleotide':
                if batched:
                    require(profile=='knucleotide-batched' and build['command'][1]=='multicore' and report['workers']==8,
                            'Batched K-nucleotide backend')
                    group = next(g for g in bench['groups'] if g['language']=='futhark')
                    parent = pool[group['fast']]
                    require(parent['profile']=='knucleotide-8', 'Expected original library-based program')
                else:
                    require(profile=='knucleotide-8' and build['command'][1]=='c' and report['workers']==1,
                            'K-nucleotide backend')
                    parent=data['program_inventory'][selection[profile+'.fut']]
                    require(parent['eligible_for_chart'] is False and parent['key'] not in pool, 'Old custom table policy')
                    require(not any(g['language']=='futhark' for g in bench['groups']), 'Duplicate K-nucleotide group')
                    group=dict(language='futhark',label='Futhark',programs=[],formatted_fast=None,formatted_small=None)
                    bench['groups'].append(group)
                sources.extend([PACKET/'stdlib/common.fut',PACKET/'futhark.c'])
                sources.extend(sorted(file.relative_to(root) for file in (root/PACKET/'lib').rglob('*.fut')))
                require(len(sources) == 12 and
                        PACKET / 'lib/github.com/diku-dk/containers/map/hashmap.fut' in sources,
                        'K-nucleotide dependencies')
            else:
                group=next(g for g in bench['groups'] if g['language']=='futhark')
                parent=pool[selection[profile+'.fut']]
                require(parent['key'] in group['programs'] and parent['benchmark']==b,profile+' parent')
                for digest in parent['files'][1:]:
                    name=data['files'][digest]['name']
                    sources.append(PACKET/name if name=='futhark.c' else PACKET/'stdlib'/name)
            digests=[sha(root/file) for file in sources]
            require(digests[0]==build['source_sha256'] and all(
                report['source_pins'][str(file.relative_to(PACKET))]==digest for file,digest in zip(sources,digests)),profile+' sources')
            for file,digest in zip(sources,digests):
                raw=(root/file).read_text()
                data['files'].setdefault(digest,dict(sha256=digest,name=file.name,path=str(file),archive_path=str(file),code=raw))
                require(data['files'][digest]['code']==raw,profile+' source content')
                data['archive_paths'][str(file)]=str(file)
            roles={}
            for i,(file,digest) in enumerate(zip(sources,digests)):
                if not i:
                    continue
                if b=='knucleotide' and i>=3:
                    roles[digest]=dict(role='runtime-support', source_path=str(file),path=str(file),
                        support_category='third-party-library',included_in_application_loc=False,
                        loc_note='Unmodified DIKU package source, excluded from application LOC.')
                else:
                    roles[digest]=dict(parent['file_roles'][parent['files'][i]],source_path=str(file),path=str(file))
            lines=[s for s in (root/sources[0]).read_text().splitlines() if s.strip() and not s.lstrip().startswith('--')]
            loc=len(lines)
            if digests[0]==parent['files'][0]:
                require(loc==parent['loc'],profile+' line count')
            runs=[r for r in report['runs'] if r['profile']==profile]
            samples=[r['elapsed_seconds'] for r in runs]
            require(len(runs)==3 and all(r['valid'] for r in runs),profile+' launch set')
            elapsed=statistics.median(samples)
            identity='futhark-1.0.1-'+profile
            key=b+':'+identity
            require(key not in pool and loc>=bench['baseline_loc'] and elapsed>=bench['baseline_seconds'],key+' baseline')
            if batched:
                require(elapsed < parent['seconds'] and digests[1:] == parent['files'][1:],
                        'Batched program must improve the median with the same support code')
            single = report['workers'] == 1
            row=dict(key=key,id=identity,receipt_key=identity,profile=profile,benchmark=b,language='futhark',
                     variant='1.0.1',parent_program=parent['key'],loc=loc,canonical_loc=loc,physical_loc=loc,
                     loc_metric='assignment-normalized',files=digests,file_roles=roles,seconds=elapsed,samples=samples,
                     timing_sd=statistics.stdev(samples),native_observations=3,execution_mode='aot',
                     eligible_for_chart=True,source_work_qualified=True,full_workload_qualified=True,
                     required_work_validated=True,formatted_loc=None,formatted_x=None,formatted_loc_complete=False,
                     formatted_loc_status='unavailable',report=path,source_report=path,report_sha256=evidence['sha256'],
                     retained_source_revision=BATCHED_REVISION if batched else REVISION,source_url=proof(root,sources[0])['url'],
                     source_link_label='Exact Futhark source',source_provenance=('Futhark CPU port using DIKU containers and the single-threaded C backend.' if single else 'Futhark CPU port with an eight-worker multicore build.'),
                     command=runs[0]['command'],cwd='$WORK',runtime_environment=dict(PATH='/usr/bin:/bin',LC_ALL='C',LANG='C',TZ='UTC'),
                     binary_sha256=build['binary_sha256'],compiler_sha256=report['compiler_sha256'],
                     sample_execution_metadata=runs,timing_boundary=BOUNDARY,
                     runtime_policy='Futhark C · 1 worker' if single else 'Futhark multicore · 8 workers',
                     timing_summary='Three full processes on Apple M3, AC power, Low Power Mode off.',
                     full_output_validation=dict(all_samples_passed=True,validated_processes=3,evidence=evidence),
                     x=loc/bench['baseline_loc'],y=elapsed/bench['baseline_seconds'])
            row['authorship']=bound_authorship(data,row,root)
            row['publication_record']=copy.deepcopy(row)
            pool[key]=data['program_inventory'][key]=row
            group['programs'].append(key)
            keys.append(key)
    required = {'knucleotide'} if batched else set(FULL)-{'binarytrees'}
    require(len(keys)==(1 if batched else 17) and {pool[k]['benchmark'] for k in keys}==required,'coverage')
    for bench in benches.values():
        for group in bench['groups']:
            if group['language']!='futhark':continue
            candidates=[pool[k] for k in group['programs']]
            group['fast']=min(candidates,key=lambda p:(p['seconds'],p['loc'],p['key']))['key']
            group['small']=min(candidates,key=lambda p:(p['loc'],p['seconds'],p['key']))['key']
    lang=next(l for l in data['languages'] if l['key']=='futhark')
    if batched:
        lang['coverage_note'] = ('Nine of ten workloads qualify. The fastest Futhark 1.0.1 programs use '
                                 'eight CPU workers, including K-nucleotide with DIKU containers. '
                                 'Binary trees requires separate node allocations retained through construction.')
        data['protocol'][BATCHED_PROTOCOL] = BOUNDARY
        return data, keys
    lang['unsupported_benchmarks'].remove('knucleotide')
    for field in ('timed_benchmarks','source_benchmarks'):
        lang[field]=[b for b in benches if b!='binarytrees']
    lang['coverage_note']=('Nine of ten workloads qualify. Futhark 1.0.1 uses eight CPU workers for eight workloads '
                           'and the single-threaded C backend with the DIKU containers library for K-nucleotide. '
                           'Binary trees requires separate node allocations retained through construction.')
    data['protocol'][PROTOCOL]=BOUNDARY
    return data,keys


def apply():
    paths=['data/benchmarks.json','data/languages.json','data/reproducibility.json','data/authorship-audit.json',str(LOGICAL)]
    originals={p:(ROOT/p).read_bytes() for p in paths}
    before,languages,_,audit,logical=map(json.loads,originals.values())
    require(logical['catalog_sha256']==hashlib.sha256(originals[paths[0]]).hexdigest(),'stale source qualification')
    subprocess.run([sys.executable,str(ROOT/PACKET/'verify.py')],check=True)
    batched = PROTOCOL in before['protocol']
    data,keys=append_catalog(before, batched=batched)
    meta=languages['languages']['futhark']
    meta['displayed_program_count']=sum(p['language']=='futhark' for p in data['programs'].values())
    reports = [BATCHED_REPORT] if batched else sorted(INITIAL_REPORTS)
    meta['measurement_basis'].extend(proof(ROOT,p) for p in reports)
    from build_reproducibility import build as build_index
    def dump(obj,ascii=True,sort=False):
        return (json.dumps(obj,ensure_ascii=ascii,sort_keys=sort,indent=2,allow_nan=False)+'\n').encode()
    raw=dump(data)
    reproduction=build_index(data,catalog_raw=raw)
    authors=[p['authorship'] for p in {**data['program_inventory'],**data['programs']}.values()]
    audit.update(programs=len(authors),kinds=dict(collections.Counter(a['kind'] for a in authors)),
                 license_status=dict(collections.Counter(a['license']['status'] for a in authors)),
                 ai_status=dict(collections.Counter(a['ai']['status'] for a in authors)),
                 origin_status=dict(collections.Counter(a['origin_status'] for a in authors)))
    logical['catalog_sha256']=hashlib.sha256(raw).hexdigest()
    outputs=dict(zip(paths,[raw,dump(languages),dump(reproduction,False),dump(audit),dump(logical,False,True)]))
    record = 'batched-admission.json' if batched else 'admission.json'
    revision = BATCHED_REVISION if batched else REVISION
    outputs[str(PACKET/record)]=dump(dict(programs=keys,revision=revision,samples=3*len(keys)))
    require(all((ROOT/k).read_bytes()==v for k,v in originals.items()),'catalog changed during import')
    for path,contents in outputs.items():
        (ROOT/path).write_bytes(contents)


if __name__=='__main__':
    apply()
