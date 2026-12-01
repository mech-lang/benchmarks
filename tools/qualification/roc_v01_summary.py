"""Summarize independently qualified Roc sources without admitting partial runs."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import statistics
import subprocess

import roc_v01 as r

MECH_INTERPRETER_REPORT = 'experiments/mech/interpreted-whole-process-v1/run-v1/report.json'


def count_lines(text):
    return sum(bool(line.strip()) and not line.lstrip().startswith('#') for line in text.splitlines())


def source_revision(rows, preferred):
    paths = {row['source'] for row in rows}
    for plan_path in {row['plan'] for row in rows}:
        plan = json.loads((r.ROOT/plan_path).read_text())
        paths.add(plan_path)
        paths.update(dep['source'] for dep in plan.get('dependencies', []))
    ordered = sorted(paths)
    digests = subprocess.check_output(['git', 'hash-object', '--stdin-paths'], cwd=r.ROOT,
                                      input='\n'.join(ordered)+'\n', text=True).splitlines()
    expected = dict(zip(ordered, digests, strict=True))
    for rev in dict.fromkeys([preferred or 'HEAD', 'HEAD']):
        tree = subprocess.check_output(['git', 'ls-tree', '-r', rev, '--', *ordered], cwd=r.ROOT, text=True)
        actual = {}
        for line in tree.splitlines():
            obj, path = line.split('\t', 1)
            actual[path] = obj.split()[2]
        if actual == expected:
            return subprocess.check_output(['git','rev-parse',rev], cwd=r.ROOT, text=True).strip()
    raise ValueError('Commit the qualified source, manifest and dependency files before summarizing')


def authored_platform_lines(plan):
    platform = plan['platform']
    if 'patch' not in platform:
        return {}
    counts = {}
    for dep in plan.get('dependencies', []):
        source = r.ROOT/dep['source']
        if source.suffix not in ('.roc', '.rs'):
            continue
        counts[source.name] = sum(bool(line.strip()) and not line.lstrip().startswith(('# ', '##', '//'))
                                  for line in source.read_text().splitlines())
    # Count authored source additions to upstream files, including modified declarations.
    # Dependency resolution and generated ABI files have separate hashes in the manifest.
    current = None
    for line in (r.ROOT/platform['patch']).read_text().splitlines():
        if line.startswith('+++ '):
            current = line[4:].removeprefix('b/')
        elif current and current.endswith(('.rs','.roc')) and line.startswith('+'):
            code = line[1:].strip()
            if code and not code.startswith(('# ', '##', '//')):
                counts[current] = counts.get(current, 0) + 1
    return counts


def shortest_source(candidates, size_field):
    minimum = min(row[size_field] for row in candidates)
    shortest = [row for row in candidates if row[size_field] == minimum]
    measured = [row for row in shortest if row.get('mode') == 'interpreter']
    failures = {row['name'] for row in shortest if row.get('stages', {}).get('full-interpreter') == 'FAILED'}
    if measured:
        chosen = min(measured, key=lambda row: (row['seconds'], row['name']))
    else:
        chosen = min(shortest, key=lambda row: (row['name'] in failures, row['name']))
    fields = ('name', 'source', 'plan', 'loc', 'authored_binding_loc', 'application_and_binding_loc')
    result = {key: chosen[key] for key in fields}
    if measured:
        result.update(interpreter_report=chosen['report'], interpreter_seconds=chosen['seconds'])
    elif chosen['name'] in failures:
        result['failed_interpreter_report'] = str(Path(chosen['plan']).parent/'full-interpreter/report.json')
    return result


def pareto_frontier(candidates, size_field):
    frontier = []
    for row in sorted(candidates, key=lambda p: (p[size_field], p['seconds'], p['name'])):
        if not frontier or row['seconds'] < frontier[-1]['seconds']:
            frontier.append({'name':row['name'], size_field:row[size_field], 'seconds':row['seconds']})
    return frontier


def write_interpreted_results(benchmarks, reference_revision):
    text = ['# Roc 0.1.0 interpreted benchmarks on Apple M3', '',
            'The fastest column uses the lowest full-input median from three fresh Roc interpreter processes. '
            'The shortest column uses formatted, nonblank, noncomment Roc application lines among sources '
            'that passed the workload checks. Its runtime appears when that source has three full interpreter runs. '
            'Seconds include startup, preparation, execution, output and exit. The multiple is Roc time divided by Mech interpreted time.', '',
            '| Workload | Fastest Roc · s | LOC | Roc / Mech | Shortest Roc · LOC | Time · s | Roc / Mech | Mech · s |',
            '|---|---:|---:|---:|---:|---:|---:|---:|']
    def link(path, label):
        return f"[{label}]({(r.ROOT/path).relative_to(r.HERE).as_posix()})"
    binding_notes = set()
    for bench in benchmarks:
        peer = bench['saved_m3_mech_interpreted']['seconds']
        mode = bench['modes'].get('interpreter')
        fastest = mode['fast'] if mode else None
        shortest = bench['shortest_checked']
        cells = [bench['title']]
        if fastest:
            cells.extend([link(fastest['report'], f"{fastest['seconds']:.4f}"), link(fastest['source'], fastest['loc']), f"{fastest['seconds']/peer:.2f}×"])
        else:
            cells.extend(['Pending', '—', '—'])
        cells.append(link(shortest['source'], shortest['loc']))
        if shortest.get('interpreter_report'):
            cells.extend([link(shortest['interpreter_report'], f"{shortest['interpreter_seconds']:.4f}"),
                          f"{shortest['interpreter_seconds']/peer:.2f}×"])
        elif shortest.get('failed_interpreter_report'):
            cells.extend([link(shortest['failed_interpreter_report'], 'Incomplete'), '—'])
        else:
            cells.extend(['Pending', '—'])
        cells.append(f'{peer:.4f}')
        text.append('| ' + ' | '.join(cells) + ' |')
        for row in (fastest, shortest):
            if row and row.get('authored_binding_loc'):
                binding_notes.add(f"{bench['title']} uses {row['loc']} lines of Roc and "
                                  f"{link(row['plan'],str(row['authored_binding_loc'])+' lines of custom bindings')} "
                                  f"({row['application_and_binding_loc']} authored lines total).")
        combined = bench['shortest_checked_with_bindings']
        if combined['name'] != shortest['name']:
            detail = f"For {bench['title']}, counting all authored lines favors the {link(combined['source'], str(combined['application_and_binding_loc'])+'-line implementation')}."
            if combined.get('interpreter_report'):
                detail += f" Its interpreter median is {link(combined['interpreter_report'], format(combined['interpreter_seconds'], '.4f')+' s')} ({combined['interpreter_seconds']/peer:.2f}× Mech)."
            elif combined.get('failed_interpreter_report'):
                detail += f" Its {link(combined['failed_interpreter_report'], 'full interpreter run')} ended before three successful samples."
            else:
                detail += ' Its full interpreter median is pending.'
            binding_notes.add(detail)
    if binding_notes:
        for note in sorted(binding_notes):
            text += ['', note]
    text += ['', f'[Mech interpreted reference measurements](https://github.com/mech-lang/benchmarks/blob/'
             f'{reference_revision}/{MECH_INTERPRETER_REPORT}) · '
             '[All qualified variants and individual observations](optimization-audit.json)', '']
    (r.HERE/'interpreted-results.md').write_text('\n'.join(text))


def collect(plan_path,full_path,mode):
    plan=json.loads(plan_path.read_text())
    report=json.loads(full_path.read_text())
    if report['status']!='PASSED':return []
    assert report['stage']=='full' and report['active'] is None and report['sources_unchanged']
    assert report['host']['hardware']=='Apple M3' and report['host']['architecture']=='arm64'
    assert report['toolchain_sha256']==r.sha(plan_path)
    rows=[]
    excluded=r.exclusions()
    for profile in plan['profiles']:
        if profile['source_sha256'] in excluded:continue
        cases=[c for c in report['cases'] if c['name']==profile['name'] and c['execution_mode']==mode]
        if not cases:continue
        assert len(cases)==3 and {c['case'] for c in cases}=={'full-1','full-2','full-3'}
        source=r.ROOT/profile['source']
        assert r.sha(source)==profile['source_sha256']==report['sources'][profile['source']]
        for dependency in plan.get('dependencies',[]):
            assert r.sha(r.ROOT/dependency['source'])==dependency['source_sha256']==report['sources'][dependency['source']]
        for case in cases:
            assert case['valid'] and not case['timed_out'] and case['exit_code']==0
            assert case['source_sha256']==profile['source_sha256']
            assert case['compiler_sha256']==plan['compiler_sha256']
            assert case['n']==r.FULL[profile['benchmark']][0]
            assert case['stderr']['bytes']==0
            if profile['benchmark']=='nbody':
                output=r.ROOT/case['stdout']['path']
                assert r.sha(output)==case['stdout']['sha256']
                assert r.energy_output(output.read_bytes(),b'-0.169075164\n-0.169059907\n')
            else:
                assert (case['stdout']['bytes'],case['stdout']['sha256'])==tuple(r.FULL[profile['benchmark']][1:])
            if mode=='interpreter':
                command=case['command']
                assert command[:6]==[plan['compiler'],'run','--opt=interpreter','--no-cache','--no-color','--jobs=1']
                assert Path(command[6]).as_posix().endswith('/'+profile['source'])
                if command[7:8]==['--interpreted-parent']:
                    assert command[8:10]==[plan['compiler'],command[6]], 'Workers must interpret the same program'
            assert case['competitors_before']==case['competitors_after']==[]
            assert 'AC Power' in case['power_before']['supply'] and 'AC Power' in case['power_after']['supply']
            for state in (case['power_before'],case['power_after']):
                settings=[line.split()[-1] for line in state['settings'].splitlines() if 'lowpowermode' in line]
                assert settings and all(value=='0' for value in settings)
        inputs=[report['input_pins'][c['stdin']] if profile['benchmark'] in r.STDIN else None for c in cases]
        assert all(item==inputs[0] for item in inputs)
        data=source.read_bytes()
        loc=count_lines(data.decode())
        assert loc==profile['loc']==profile['formatted_loc']
        binding_lines=authored_platform_lines(plan)
        times=[c['elapsed_seconds'] for c in cases]
        rows.append(dict(name=profile['name'],benchmark=profile['benchmark'],mode=mode,
                         source=profile['source'],source_sha256=profile['source_sha256'],
                         plan=str(plan_path.relative_to(r.ROOT)),plan_sha256=r.sha(plan_path),
                         report=str(full_path.relative_to(r.ROOT)),report_sha256=r.sha(full_path),
                         seconds=statistics.median(times),stdev_seconds=statistics.stdev(times),samples=times,
                         stdin=inputs[0],workload_size=cases[0]['n'],
                         loc=loc,formatted_loc=loc,physical_lines=len(data.decode().splitlines()),
                         authored_binding_lines=binding_lines,authored_binding_loc=sum(binding_lines.values()),
                         application_and_binding_loc=loc+sum(binding_lines.values()),
                         source_bytes=len(data),gzip_bytes=len(gzip.compress(data,compresslevel=9,mtime=0)),
                         public_dependencies=plan.get('integer_library') or plan.get('regex_library'),changes=profile.get('changes')))
    return rows


def interpreter_peer(peer, receipt, measured):
    key=peer['key']
    trial=receipt['programs'][key]
    assert trial['benchmark']==peer['benchmark'] and trial['source_sha256'] in peer['files']
    assert trial['phase']=='fresh-full-process' and trial['command'][2]=='resident'
    times=trial['samples_seconds']
    assert len(times)==3 and times==peer['samples']
    assert statistics.median(times)==trial['median_seconds']==peer['seconds']
    assert len(trial['sample_validation'])==3 and all(s['reference_match'] for s in trial['sample_validation'])
    n,count,digest=r.FULL[trial['benchmark']]
    if trial['benchmark']=='nbody':
        assert trial['expected_output']['energies']==[-0.169075164,-0.169059907]
    else:
        assert (trial['expected_output']['bytes'],trial['expected_output']['sha256'])==(count,digest)
    stdin=trial['stdin']
    if stdin is not None:
        stdin={k:stdin[k] for k in ('bytes','sha256')}
    else:
        assert int(trial['command'][3])==n
    for candidate in measured:
        assert candidate['workload_size']==n and candidate['stdin']==stdin, 'Input differs from the Mech interpreter cohort'
    return dict(program=key,seconds=peer['seconds'],source_sha256=trial['source_sha256'],samples=times,
                report=MECH_INTERPRETER_REPORT,workload_size=n,stdin=stdin)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-commit')
    args=parser.parse_args()
    reference_revision=json.loads((r.HERE/'toolchain.json').read_text())['source_base_revision']
    reference_bytes=subprocess.check_output(['git','show',reference_revision+':data/benchmarks.json'],cwd=r.ROOT)
    reference=json.loads(reference_bytes)
    peer_bytes=subprocess.check_output(['git','show',reference_revision+':'+MECH_INTERPRETER_REPORT],cwd=r.ROOT)
    peer_report=json.loads(peer_bytes)
    assert peer_report['status']=='complete' and peer_report['sample_count']==3 and not peer_report['integrity_errors']
    rows=collect(r.HERE/'toolchain.json',r.HERE/'full-aot/report.json','aot')
    for full in sorted((r.HERE/'base-interpreter').glob('*/report.json')):
        rows.extend(collect(r.HERE/'toolchain.json',full,'interpreter'))
    attempts=[]
    excluded=r.exclusions()
    for folder in sorted((r.HERE/'candidates').iterdir()):
        plan_path=folder/'toolchain.json'
        plan=json.loads(plan_path.read_text());profile=plan['profiles'][0]
        attempt=dict(name=profile['name'],benchmark=profile['benchmark'],source=profile['source'],source_sha256=profile['source_sha256'],stages={})
        if profile['source_sha256'] in excluded:
            attempt['excluded']=excluded[profile['source_sha256']]
        for stage in ['build','bounded','full-aot','full-interpreter']:
            path=folder/stage/'report.json'
            if path.exists():attempt['stages'][stage]=json.loads(path.read_text())['status']
        required=folder/'required-work.json'
        if required.exists() and attempt['stages'].get('bounded')=='PASSED' and 'excluded' not in attempt:
            review=json.loads(required.read_text())
            if review['status']=='PASSED_SOURCE_AND_BOUNDED_ALLOCATION_REVIEW':
                assert review['sources'][profile['source']]==profile['source_sha256']==r.sha(r.ROOT/profile['source'])
                assert review['bounded']['sha256']==r.sha(folder/'bounded/report.json')
                binding_loc=sum(authored_platform_lines(plan).values())
                attempt.update(loc=profile['loc'],plan=str(plan_path.relative_to(r.ROOT)),
                               authored_binding_loc=binding_loc,application_and_binding_loc=profile['loc']+binding_loc)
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
            if mode=='interpreter':
                summary['saved_m3_mech_interpreted']=interpreter_peer(peer,peer_report,candidates)
            if not candidates:continue
            for candidate in candidates:candidate['x_saved_mech_'+execution]=candidate['seconds']/peer['seconds']
            fastest=min(candidates,key=lambda p:(p['seconds'],p['loc'],p['name']))
            smallest=min(candidates,key=lambda p:(p['loc'],p['seconds'],p['name']))
            summary['modes'][mode]=dict(candidates=len(candidates),fast=fastest,small=smallest,
                                        frontier=pareto_frontier(candidates,'loc'),
                                        frontier_with_bindings=pareto_frontier(candidates,'application_and_binding_loc'))
        qualified=[p for p in rows if p['benchmark']==benchmark['key']]
        checked=[p for p in attempts if p['benchmark']==benchmark['key'] and 'loc' in p]
        summary['shortest_checked']=shortest_source(qualified+checked,'loc')
        summary['shortest_checked_with_bindings']=shortest_source(qualified+checked,'application_and_binding_loc')
        summaries.append(summary)
    report=dict(schema='roc-optimization-audit.v2',status='IN_PROGRESS',compiler='Roc 0.1.0',host='Apple M3',
                source_commit=source_revision(rows+[b[k] for b in summaries for k in ('shortest_checked','shortest_checked_with_bindings')],args.source_commit),
                reference_data_sha256=hashlib.sha256(reference_bytes).hexdigest(),
                reference_data_revision=reference_revision,
                mech_interpreter_receipt_sha256=hashlib.sha256(peer_bytes).hexdigest(),
                selection_rule='Fastest and smallest are selected independently from complete, qualified, three-sample cohorts. These are best observed candidates, not a proof of global optimality.',
                loc_rule='Roc 0.1.0 formatter output; exclude blank and comment-only lines. No packed independent statements. General public dependencies are attributed separately.',
                gzip_rule='gzip level 9, mtime 0, complete application source; general public dependencies excluded and identified separately.',
                timing_boundary=r.BOUNDARY,benchmarks=summaries,qualified_profiles=rows,attempts=attempts)
    native_complete=all('aot' in row['modes'] for row in summaries)
    interpreter_complete=all('interpreter' in row['modes'] for row in summaries)
    if native_complete:report['status']='NATIVE_COMPLETE_INTERPRETED_FULL_PENDING'
    if interpreter_complete and native_complete:
        report['status']='FULL_INPUT_COVERAGE_COMPLETE'
        if all(b[k].get('interpreter_report') for b in summaries for k in ('shortest_checked','shortest_checked_with_bindings')):
            report['status']='FULL_INPUT_AND_SHORTEST_COVERAGE_COMPLETE'
    r.atom(r.HERE/'optimization-audit.json',report)
    write_interpreted_results(summaries, reference_revision)
    print(report['status'],len(rows),'qualified mode/source profiles',flush=True)
    for row in summaries:
        if 'aot' not in row['modes']:continue
        fast=row['modes']['aot']['fast'];small=row['modes']['aot']['small']
        print(f"{row['title']}: {fast['seconds']:.4f} s / {fast['x_saved_mech_aot']:.3f} x Mech AOT; fast {fast['loc']} LOC; smallest {small['loc']} LOC ({small['seconds']:.4f} s)")


if __name__=='__main__':main()
