"""Summarize independently qualified Roc sources without admitting partial runs."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import statistics
import subprocess

import roc_v01 as r


def count_lines(text):
    return sum(bool(line.strip()) and not line.lstrip().startswith('#') for line in text.splitlines())


def write_interpreted_results(benchmarks, reference_revision):
    text = ['# Roc 0.1.0 interpreted benchmarks on Apple M3', '',
            'Each Roc time is the lowest median among the completed three-run cohorts for that workload. '
            'Both interpreters include startup, source preparation, execution, output and shutdown. '
            'The multiple is Roc seconds divided by Mech interpreted seconds.', '',
            '| Workload | Roc interpreted (s) | Mech interpreted (s) | Roc / Mech | Roc implementation |',
            '|---|---:|---:|---:|---|']
    for bench in benchmarks:
        peer = bench['saved_m3_mech_interpreted']['seconds']
        mode = bench['modes'].get('interpreter')
        if not mode:
            text.append(f"| {bench['title']} | Pending | {peer:.4f} | — | — |")
            continue
        best = mode['fast']
        source = (r.ROOT/best['source']).relative_to(r.HERE).as_posix()
        receipt = (r.ROOT/best['report']).relative_to(r.HERE).as_posix()
        text.append(f"| {bench['title']} | [{best['seconds']:.4f}]({receipt}) | {peer:.4f} "
                    f"| {best['x_saved_mech_interpreted']:.2f}× | [{best['name']}]({source}) |")
    text += ['', f'[Mech interpreted reference measurements](https://github.com/mech-lang/benchmarks/blob/'
             f'{reference_revision}/experiments/mech/interpreted-whole-process-v1/run-v1/report.json) · '
             '[All qualified variants and individual observations](optimization-audit.json)', '']
    (r.HERE/'interpreted-results.md').write_text('\n'.join(text))


def collect(plan_path,full_path,mode):
    plan=json.loads(plan_path.read_text())
    report=json.loads(full_path.read_text())
    if report['status']!='PASSED':return []
    rows=[]
    for profile in plan['profiles']:
        cases=[c for c in report['cases'] if c['name']==profile['name'] and c['execution_mode']==mode]
        if len(cases)!=3:continue
        source=r.ROOT/profile['source']
        assert r.sha(source)==profile['source_sha256']==report['sources'][profile['source']]
        for dependency in plan.get('dependencies',[]):
            assert r.sha(r.ROOT/dependency['source'])==dependency['source_sha256']==report['sources'][dependency['source']]
        for case in cases:
            assert case['valid'] and not case['timed_out'] and case['exit_code']==0
            assert case['source_sha256']==profile['source_sha256']
            assert case['compiler_sha256']==plan['compiler_sha256']
            assert case['n']==r.FULL[profile['benchmark']][0]
            assert case['competitors_before']==case['competitors_after']==[]
            assert 'AC Power' in case['power_before']['supply'] and 'AC Power' in case['power_after']['supply']
        data=source.read_bytes()
        times=[c['elapsed_seconds'] for c in cases]
        rows.append(dict(name=profile['name'],benchmark=profile['benchmark'],mode=mode,
                         source=profile['source'],source_sha256=profile['source_sha256'],
                         plan=str(plan_path.relative_to(r.ROOT)),plan_sha256=r.sha(plan_path),
                         report=str(full_path.relative_to(r.ROOT)),report_sha256=r.sha(full_path),
                         seconds=statistics.median(times),stdev_seconds=statistics.stdev(times),samples=times,
                         loc=count_lines(data.decode()),formatted_loc=count_lines(data.decode()),
                         source_bytes=len(data),gzip_bytes=len(gzip.compress(data,compresslevel=9,mtime=0)),
                         public_dependencies=plan.get('regex_library'),changes=profile.get('changes')))
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-commit')
    args=parser.parse_args()
    reference_revision=json.loads((r.HERE/'toolchain.json').read_text())['source_base_revision']
    reference_bytes=subprocess.check_output(['git','show',reference_revision+':data/benchmarks.json'],cwd=r.ROOT)
    reference=json.loads(reference_bytes)
    rows=collect(r.HERE/'toolchain.json',r.HERE/'full-aot/report.json','aot')
    attempts=[]
    for folder in sorted((r.HERE/'candidates').iterdir()):
        plan_path=folder/'toolchain.json'
        plan=json.loads(plan_path.read_text());profile=plan['profiles'][0]
        attempt=dict(name=profile['name'],benchmark=profile['benchmark'],source=profile['source'],source_sha256=profile['source_sha256'],stages={})
        for stage in ['build','bounded','full-aot','full-interpreter']:
            path=folder/stage/'report.json'
            if path.exists():attempt['stages'][stage]=json.loads(path.read_text())['status']
        attempts.append(attempt)
        for mode,stage in [('aot','full-aot'),('interpreter','full-interpreter')]:
            path=folder/stage/'report.json'
            if path.exists():rows.extend(collect(plan_path,path,mode))
    summaries=[]
    for benchmark in reference['benchmarks']:
        summary=dict(benchmark=benchmark['key'],title=benchmark['title'],workload=benchmark['workload'],
                     modes={})
        for mode,language,execution in [('aot','mech','aot'),('interpreter','mech-resident','interpreted')]:
            group=next(g for g in benchmark['groups'] if g['language']==language)
            peer=reference['programs'][group['fast']]
            assert peer['execution_mode']==execution
            summary['saved_m3_mech_'+execution]=dict(program=group['fast'],seconds=peer['seconds'])
            candidates=[p for p in rows if p['benchmark']==benchmark['key'] and p['mode']==mode]
            if not candidates:continue
            for candidate in candidates:candidate['x_saved_mech_'+execution]=candidate['seconds']/peer['seconds']
            fastest=min(candidates,key=lambda p:(p['seconds'],p['loc'],p['name']))
            smallest=min(candidates,key=lambda p:(p['loc'],p['seconds'],p['name']))
            summary['modes'][mode]=dict(candidates=len(candidates),fast=fastest,small=smallest)
        summaries.append(summary)
    report=dict(schema='roc-optimization-audit.v2',status='IN_PROGRESS',compiler='Roc 0.1.0',host='Apple M3',
                source_commit=args.source_commit,reference_data_sha256=hashlib.sha256(reference_bytes).hexdigest(),
                reference_data_revision=reference_revision,
                selection_rule='Fastest and smallest are selected independently from complete, qualified, three-sample cohorts. These are best observed candidates, not a proof of global optimality.',
                loc_rule='Roc 0.1.0 formatter output; exclude blank and comment-only lines. No packed independent statements. General public dependencies are attributed separately.',
                gzip_rule='gzip level 9, mtime 0, complete application source; general public dependencies excluded and identified separately.',
                timing_boundary=r.BOUNDARY,benchmarks=summaries,qualified_profiles=rows,attempts=attempts)
    native_complete=all('aot' in row['modes'] for row in summaries)
    interpreter_complete=all('interpreter' in row['modes'] for row in summaries)
    if native_complete:report['status']='NATIVE_COMPLETE_INTERPRETED_FULL_PENDING'
    if interpreter_complete and native_complete:report['status']='COMPLETE_MEASURED_POOL'
    r.atom(r.HERE/'optimization-audit.json',report)
    write_interpreted_results(summaries, reference_revision)
    print(report['status'],len(rows),'qualified mode/source profiles',flush=True)
    for row in summaries:
        if 'aot' not in row['modes']:continue
        fast=row['modes']['aot']['fast'];small=row['modes']['aot']['small']
        print(f"{row['title']}: {fast['seconds']:.4f} s / {fast['x_saved_mech_aot']:.3f} x Mech AOT; fast {fast['loc']} LOC; smallest {small['loc']} LOC ({small['seconds']:.4f} s)")


if __name__=='__main__':main()
