"""Admit verified Roc 0.1.0 cohorts without changing other languages' observations."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import subprocess

ROOT=Path(__file__).resolve().parents[2]
HERE=Path('experiments/roc/v0.1.0')
FULL={
    'nbody':(50000000,None,None),
    'mandelbrot':(16000,32000015,'609262469ee6a0262ccd03932e557f745c9e7b997ad17835a02a0232a64807be'),
    'knucleotide':(25000000,259,'f8c042fe770dda8f870b967605ea40ca2e353f2bdf92e89a327209dd31d445c7'),
    'spectralnorm':(5500,12,'f9d5b5e3eb7657cf1bbba4cc856651864df9cd9fd9a6be9b9bc5fcbb67150deb'),
    'revcomp':(25000000,254166745,'e5730d4fd55c464f276e5c6062c80f46e0a735281de15d8c957e2731a9baf70e'),
    'fannkuchredux':(12,29,'4265a65135c506a68d90d6474003fb9030b7ee244a06c046bd89b3932a28ce20'),
    'fasta':(25000000,254166745,'3fcf4f78104c8a65ef210fe1d469f4e473456c791225f2f1f9114f4986aa09fa'),
    'binarytrees':(21,455,'341de11a51feab3d8122b4b5d6a68b038a2d14434aa9bc2372f39300bf5f48e1'),
    'regexredux':(5000000,298,'a37e6da1d43b332d5c0f4fc25b76090e9095d4c97c25f1a7186385e87706e4af'),
    'pidigits':(10000,16893,'bdfa7b6c756d96492f472f97aee9cc139bee954d271eacedfd7ace5d2875f06c'),
}
SOURCE_COMMIT='01488f8f3'
COMPILER_SHA='6ef8767fc1f220d21d368dbefa794689f2d5b86275e6f6b53cffe6be86dca223'
MODE_LANGUAGE={'aot':'roc','interpreter':'roc-interpreted'}
LABELS={'roc':'Roc (AOT)','roc-interpreted':'Roc (interpreted)'}


def digest(raw):return hashlib.sha256(raw).hexdigest()

def read(path):return json.loads(Path(path).read_text())

def require(value,message):
    if not value:raise ValueError(message)

def save(path,value):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def pin(root,relative):return dict(path=str(relative),sha256=digest((root/relative).read_bytes()))

def fingerprint(value):return digest(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode())


def reconcile(root,mode,relative):
    plan=read(root/HERE/'toolchain.json');report=read(root/relative)
    require(plan['version']=='0.1.0' and plan['compiler_sha256']==COMPILER_SHA,'Wrong Roc release')
    require(report['status']=='PASSED' and report['stage']=='full' and report['active'] is None,'Incomplete full cohort')
    require(report['host']['hardware']=='Apple M3' and report['host']['architecture']=='arm64','Wrong measurement machine')
    require(report['toolchain_sha256']==digest((root/HERE/'toolchain.json').read_bytes()),'Toolchain manifest changed')
    require(len(report['cases'])==33 and report['benchmark_samples']==33,'Three full samples required for all eleven forms')
    build=read(root/report['build_report']['path'])
    require(digest((root/report['build_report']['path']).read_bytes())==report['build_report']['sha256'],'Build evidence changed')
    require(build['status']=='COMPILED_AWAITING_CONFORMANCE','Unqualified build')
    bounded=read(root/report['bounded_prerequisite']['path'])
    require(digest((root/report['bounded_prerequisite']['path']).read_bytes())==report['bounded_prerequisite']['sha256'],'Bounded evidence changed')
    require(bounded['status']=='PASSED' and len(bounded['cases'])==312,'Incomplete correctness corpus')
    work=read(root/report['required_work']['path'])
    require(digest((root/report['required_work']['path']).read_bytes())==report['required_work']['sha256'],'Required-work evidence changed')
    require(work['status']=='PASSED_SOURCE_AND_BOUNDED_ALLOCATION_REVIEW','Required work not reviewed')
    rows=[]
    for p in plan['profiles']:
        raw=(root/p['source']).read_bytes()
        require(digest(raw)==p['source_sha256'],'Application source changed')
        require(build['sources'][p['source']]==p['source_sha256']==bounded['sources'][p['source']]==work['sources'][p['source']],'Source prerequisites differ')
        cases=[c for c in report['cases'] if c['name']==p['name']]
        require(len(cases)==3 and {c['case'] for c in cases}=={'full-1','full-2','full-3'},'Wrong sample set')
        for c in cases:
            require(c['execution_mode']==mode and c['n']==FULL[p['benchmark']][0],'Wrong mode or workload')
            require(c['source_sha256']==p['source_sha256'] and c['compiler_sha256']==COMPILER_SHA,'Wrong measured source/compiler')
            require(c['valid'] and c['exit_code']==0 and not c['timed_out'],'Invalid full sample')
            require(type(c['elapsed_seconds']) in (int,float) and math.isfinite(c['elapsed_seconds']) and c['elapsed_seconds']>0,'Invalid elapsed time')
            require(c['stderr']['bytes']==0 and not c['competitors_before'] and not c['competitors_after'],'Diagnostics or contention')
            require('AC Power' in c['power_before']['supply'] and 'AC Power' in c['power_after']['supply'],'Power supply changed')
            for power in [c['power_before'],c['power_after']]:require(re.search(r'lowpowermode\s+0',power['settings']),'Low Power Mode enabled')
            require('DYLD_INSERT_LIBRARIES' not in c['environment'],'Diagnostic instrumentation in a measured run')
            if mode=='aot':
                require(c['command']==[build['artifacts'][p['name']]['path']]+([] if p['benchmark'] in {'regexredux','knucleotide','revcomp'} else [str(c['n'])]),'Wrong AOT command')
                require(c['binary_sha256']==build['artifacts'][p['name']]['sha256'],'Wrong executable')
            else:
                expected=[plan['compiler'],'run','--opt=interpreter','--no-cache','--no-color','--jobs=1',str(root/p['source'])]
                if p['benchmark'] not in {'regexredux','knucleotide','revcomp'}:expected.append(str(c['n']))
                require(c['command']==expected and c['binary_sha256']==COMPILER_SHA,'Wrong interpreter command')
            stream=root/c['stdout']['path'];process=stream.parent/'process.json'
            require(read(process)==c,'Process receipt differs')
            if c['stdout']['bytes']<=1024*1024:
                require(stream.stat().st_size==c['stdout']['bytes'] and digest(stream.read_bytes())==c['stdout']['sha256'],'Retained complete output differs')
            else:require(c['stdout'].get('retention','').startswith('Complete regular file verified after exit;'),'Missing large-output retention policy')
            if p['benchmark']!='nbody':require((c['stdout']['bytes'],c['stdout']['sha256'])==FULL[p['benchmark']][1:],'Full output differs from oracle')
            else:
                values=[float(x) for x in stream.read_text().splitlines()]
                require(len(values)==2 and all(math.isfinite(x) and abs(x-y)<=1e-8 for x,y in zip(values,[-.169075164,-.169059907])),'Wrong N-body energies')
        samples=[c['elapsed_seconds'] for c in cases]
        rows.append(dict(profile=p,cases=cases,samples=samples,seconds=statistics.median(samples),timing_sd=statistics.stdev(samples)))
    return dict(mode=mode,plan=plan,report=report,report_pin=pin(root,relative),rows=rows)


def endpoints(group,rows):
    group.update(programs=[r['key'] for r in rows],fast=min(rows,key=lambda r:(r['seconds'],r['loc'],r['key']))['key'],small=min(rows,key=lambda r:(r['loc'],r['seconds'],r['key']))['key'])
    group.update(formatted_fast=min(rows,key=lambda r:(r['seconds'],r['formatted_loc'],r['key']))['key'],formatted_small=min(rows,key=lambda r:(r['formatted_loc'],r['seconds'],r['key']))['key'])


def metadata(mode):
    language=MODE_LANGUAGE[mode]
    return dict(key=language,label=LABELS[language],family='roc',platform='native' if mode=='aot' else 'runtime',
                runtime='Roc 0.1.0 LLVM AOT' if mode=='aot' else 'Roc 0.1.0 interpreter',execution=['aot'] if mode=='aot' else ['interpreted'],
                typing='static',style=['functional'],memory=['rc'],
                note='Verified Roc 0.1.0 release; LLVM speed build.' if mode=='aot' else 'Verified Roc 0.1.0 interpreter; no language code generation or compilation cache. Fresh-process source preparation is timed.',
                sources=['https://github.com/roc-lang/roc/releases/tag/0.1.0','https://github.com/roc-lang/roc/blob/ee835686f9eae076bee7422c26e7cf8deb20aa0e/src/build/roc/Builtin.roc'])


def append(before,cohorts,root=ROOT):
    data=copy.deepcopy(before)
    previous={**before.get('program_inventory',{}),**before['programs']}
    old_roc={k:r for k,r in before['programs'].items() if r['language']=='roc'}
    base_language=copy.deepcopy(next(l for l in before['languages'] if l['key']=='roc'))
    evidence=data.setdefault('roc_v01_refresh',dict(schema='roc-0.1.0-refresh.v1',source_commit=SOURCE_COMMIT,cohorts={},historical_roc_profiles=old_roc,historical_roc_language=base_language))
    source_commit=subprocess.check_output(['git','rev-parse',SOURCE_COMMIT],cwd=root,text=True).strip()
    added=[]
    for cohort in cohorts:
        mode=cohort['mode'];language=MODE_LANGUAGE[mode];meta=metadata(mode)
        require(mode not in evidence['cohorts'],'Cohort already admitted')
        if mode=='aot':
            for key,row in list(data['programs'].items()):
                if row['language']=='roc':
                    data.setdefault('program_inventory',{})[key]=copy.deepcopy(row)
                    del data['programs'][key]
        for item in cohort['rows']:
            p=item['profile'];parent=previous[p['parent_program']];bench=next(b for b in data['benchmarks'] if b['key']==p['benchmark'])
            row=copy.deepcopy(parent)
            for field in ['authorship','source_alias_of','timing_alias_of','aliased_sample_source','publication_record','source_accounting','formatted_loc_evidence','measured_backend','runtime_evidence_scope']:
                row.pop(field,None)
            identity=p['benchmark']+'-roc-0.1.0-'+('prefix-table-' if p['name'].endswith('prefix-table') else '')+('aot' if mode=='aot' else 'interpreted')
            key=p['benchmark']+':'+identity
            require(key not in data['programs'],'Duplicate program')
            raw=(root/p['source']).read_bytes();source_url='https://github.com/mech-lang/benchmarks/blob/'+source_commit+'/'+p['source']
            data['files'][p['source_sha256']]=dict(name=Path(p['source']).name,path=p['source'],archive_path=p['source'],sha256=p['source_sha256'],code=raw.decode(),role='application',normalized_loc=p['loc'],physical_loc=p['loc'],source_url=source_url,loc_note='Roc 0.1.0 formatter; retained nonblank, noncomment Roc source-line rule; all application helpers included.')
            row.update(key=key,id=identity,benchmark=p['benchmark'],language=language,files=[p['source_sha256']],
                       loc=p['loc'],physical_loc=p['loc'],loc_metric='statement-normalized',loc_expansions=[],
                       formatted_loc=p['formatted_loc'],formatted_loc_status='verified',formatted_loc_complete=True,
                       formatted_loc_evidence=dict(formatter='Roc 0.1.0',status='verified',source_sha256=p['source_sha256'],report=str(HERE/'source-counts.json')),
                       seconds=item['seconds'],samples=item['samples'],timing_sd=item['timing_sd'],native_observations=3,
                       x=p['loc']/bench['baseline_loc'],y=item['seconds']/bench['baseline_seconds'],
                       formatted_x=p['formatted_loc']/bench['baseline_formatted_loc'] if bench.get('baseline_formatted_loc') else None,
                       report=cohort['report_pin']['path'],report_sha256=cohort['report_pin']['sha256'],
                       source_report=str(HERE/'required-work.json'),loc_report=str(HERE/'source-counts.json'),
                       command=item['cases'][0]['command'],runtime_arguments=item['cases'][0]['command'][1:],runtime_environment=item['cases'][0]['environment'],
                       execution_mode='aot' if mode=='aot' else 'interpreted',runtime_policy=meta['runtime']+'; '+('--opt=speed' if mode=='aot' else '--opt=interpreter --no-cache'),
                       runtime_support='Pinned basic-cli 0.28.1 supplies general process I/O and allocation. All workload logic and application helpers are Roc and counted in LOC.',
                       timing_boundary=cohort['report']['timing_boundary'],timing_summary='Three full-size fresh processes on Apple M3; all startup and complete output included. Exact commands, versions and per-run resources retained.',
                       binary_sha256=item['cases'][0]['binary_sha256'],compiler_sha256=COMPILER_SHA,runtime_sha256=COMPILER_SHA,
                       sample_execution_metadata=item['cases'],full_output_validation=[c['stdout']|dict(reference_match=True) for c in item['cases']],
                       required_work_validated=True,measurement_status='measured',distinct_optimization_claimed=False,
                       parent_program=p['parent_program'],source_revision=source_commit,source_url=source_url,source_link_label='Roc 0.1.0 source',
                       local_adaptation=True,adaptations=['Port of the retained Roc alpha4 source to Roc 0.1.0 syntax, nominal types and library APIs.','Correct small-input/FASTA edge cases against the shared corpus; regex counts use the standard case-sensitive patterns.'],
                       source_provenance='Locally generated adaptation in OpenAI Codex of '+p['parent_program']+'; exact model identifier unavailable. Parent source lineage is retained.',
                       chart_admission=dict(full_process_samples=3,conformance_processes=312,required_work=str(HERE/'required-work.json'),source_commit=source_commit))
            if p['benchmark']=='regexredux':row['algorithm']['reason']='Complete regex cleaning, nine independent case-sensitive searches, and five ordered substitutions. General ASCII regex AST and optional AST-derived first-byte filter remain in counted Roc source.'
            require(row['seconds']>=bench['baseline_seconds'],'New minimum time requires a normalization review')
            parent_auth=copy.deepcopy(parent.get('authorship',{}))
            row['authorship']=dict(schema='benchmark-authorship.v1',kind='local-adaptation',label='AI adaptation · Codex',origin_status='retained-parent-lineage',
                 source_sha256=[p['source_sha256']],parent_programs=[p['parent_program']],parent_sources=parent['files'],
                 sources=[dict(label='Roc 0.1.0 implementation',url=source_url,relationship='implementation')],
                 ai=dict(tool='OpenAI Codex',models=[],status='tool-recorded-model-identifier-unavailable',evidence=[str(HERE/'README.md')]),
                 license=parent_auth.get('license',{}),evidence=[str(HERE/'toolchain.json')],retained_parent_authorship=parent_auth)
            row['measured_backend']=dict(key=language,execution=row['execution_mode'],label=meta['runtime'],verified=True,
                evidence=dict(verified=True,report=cohort['report_pin']['path'],report_sha256=cohort['report_pin']['sha256'],command=row['command'],source_sha256=row['files'],
                runtime_receipt=dict(verified=True,report=str(HERE/'toolchain.json'),report_sha256=digest((root/HERE/'toolchain.json').read_bytes()),field='/version',value='0.1.0',value_encoding='literal-saved-string')))
            data['programs'][key]=row;data.setdefault('program_inventory',{})[key]=copy.deepcopy(row);added.append(key)
        candidate_language=next((l for l in data['languages'] if l['key']==language),None)
        if candidate_language is None:
            candidate_language=copy.deepcopy(base_language);data['languages'].append(candidate_language)
        candidate_language.update(key=language,label=LABELS[language],runtime=meta['runtime'],runtime_family=meta['platform'],
            execution='AOT' if mode=='aot' else 'Interpreted',execution_modes=meta['execution'],runtime_policy=meta['note'],
            line_style='solid' if mode=='aot' else 'dashed',color='#7c38f5' if mode=='aot' else '#a16bf5',classification_note=meta['note'],
            timed_benchmarks=[b['key'] for b in data['benchmarks']],source_benchmarks=[b['key'] for b in data['benchmarks']],
            formatted_timed_benchmarks=[b['key'] for b in data['benchmarks']],formatted_source_benchmarks=[b['key'] for b in data['benchmarks']],
            coverage_note='10/10 full workloads; Roc 0.1.0, eleven qualified source forms, three fresh complete-process samples each.',
            release_note='Public introduction in 2020. This cohort uses the numbered Roc 0.1.0 release of November 30, 2026; historical alpha4 samples retain their compiler identities.')
        for bench in data['benchmarks']:
            candidates=[data['programs'][key] for key in added if data['programs'][key]['language']==language and data['programs'][key]['benchmark']==bench['key']]
            group=next((g for g in bench['groups'] if g['language']==language),None)
            if group is None:group=dict(language=language);bench['groups'].append(group)
            group['label']=LABELS[language];endpoints(group,candidates)
        if mode=='interpreter':
            for group in data.get('language_groups',[]):
                if (group.get('key')=='interpreted' or ('roc' in group.get('languages',[]) and group.get('key')!='aot')) and language not in group['languages']:
                    group['languages'].append(language)
        for section,formatted in [('reference_summary',False),('formatted_reference_summary',True)]:
            rows=[]
            for bench in data['benchmarks']:
                group=next(g for g in bench['groups'] if g['language']==language);rows.append((data['programs'][group['formatted_fast' if formatted else 'fast']],data['programs'][group['formatted_small' if formatted else 'small']]))
            summary=dict(lang=language,label=LABELS[language])
            for i,kind in enumerate(['fast','small']):
                summary[kind]=dict(x=statistics.geometric_mean(pair[i]['formatted_x' if formatted else 'x'] for pair in rows),y=statistics.geometric_mean(pair[i]['y'] for pair in rows))
            data[section]=[r for r in data[section] if r['lang']!=language]+[summary]
        evidence['cohorts'][mode]=dict(**cohort['report_pin'],profiles=11,samples=33,hardware='Apple M3',version='0.1.0')
    for section in ['programs','program_inventory']:
        for key,row in before.get(section,{}).items():
            if row['language']!='roc':require(data[section][key]==row,'Non-Roc profile changed: '+key)
    for key,value in before['files'].items():require(data['files'][key]==value,'Historical source changed')
    for old in before['languages']:
        if old['key']!='roc':require(next(l for l in data['languages'] if l['key']==old['key'])==old,'Other language metadata changed')
    return data,added


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--aot-report',type=Path)
    parser.add_argument('--interpreter-report',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    cohorts=[]
    for mode,path in [('aot',args.aot_report),('interpreter',args.interpreter_report)]:
        if path:cohorts.append(reconcile(ROOT,mode,path))
    require(cohorts,'No completed cohort selected')
    before=read(ROOT/'data/benchmarks.json');after,added=append(before,cohorts)
    save(args.output,after)
    print(json.dumps(dict(candidate=str(args.output),added=len(added),non_roc_profiles_unchanged=True)))


if __name__=='__main__':main()
