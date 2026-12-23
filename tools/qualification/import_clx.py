"""Admit source-bound clx AOT observations without changing retained results."""
import argparse
import collections
import copy
import hashlib
import json
from pathlib import Path
import re
import statistics

try:
    from .lean_run import FULL
except ImportError:
    from lean_run import FULL

ROOT = Path(__file__).resolve().parents[2]
PACKET = Path('experiments/lua/clx-0.6.0')
LANGUAGE = 'lua-clx'
REPO = 'https://github.com/mech-lang/benchmarks'
SOURCE_REVISION = '0d1d6f877'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(root, relative):
    return json.loads((root / relative).read_text())


def proof(root, relative):
    return dict(path=str(relative), sha256=digest((root / relative).read_bytes()))


def validate_report(plan, bounded, full, counts, root):
    profiles = {p['benchmark']: p for p in plan['profiles']}
    assert set(profiles) == set(FULL)
    assert bounded['status'] == full['status'] == 'PASSED'
    assert len(bounded['cases']) == 149 and all(r['valid'] for r in bounded['cases'])
    assert len({(r['benchmark'], r['case']) for r in bounded['cases']}) == 149
    manifest = read(root, 'experiments/shared/bounded-corpus-v1/cases/manifest.json')
    assert {(r['benchmark'], r['case']) for r in bounded['cases']} == {(r['benchmark'], r['case']) for r in manifest['cases']}
    assert full['sources'] == bounded['sources']
    assert full['binaries'] == bounded['binaries']
    assert counts['status'] == 'REVIEWED_EXACT_SOURCES'
    assert full['bounded_prerequisite_sha256'] == proof(root, PACKET / 'bounded-all-v2/report.json')['sha256']
    results = {}
    for b, p in profiles.items():
        raw = (root / p['source']).read_bytes()
        assert digest(raw) == p['source_sha256'] == full['sources'][p['source']] == counts['units'][b]['sha256']
        rows = [r for r in full['cases'] if r['benchmark'] == b]
        assert len(rows) == 3 and {r['case'] for r in rows} == {'full-1', 'full-2', 'full-3'}
        for row in rows:
            receipt = read(root, PACKET / 'full-v1' / Path(row['stdout']['path']).parent.name / 'process.json')
            measured = copy.deepcopy(row)
            measured['stdout'].pop('retained', None)
            assert all(measured.get(k) == v for k, v in receipt.items())
            assert row['valid'] and row['exit_code'] == 0 and not row['timed_out']
            assert row['stderr']['bytes'] == 0
            assert row['elapsed_seconds'] > 0
            assert row['environment_before']['competing_jobs'] == row['environment_after']['competing_jobs'] == []
            if b != 'nbody':
                assert (row['stdout']['bytes'], row['stdout']['sha256']) == FULL[b][1:]
            assert len(row['command']) == (1 if b in {'revcomp', 'knucleotide', 'regexredux'} else 2)
            if len(row['command']) == 2:
                assert int(row['command'][1]) == FULL[b][0]
        samples = [r['elapsed_seconds'] for r in rows]
        assert full['results'][b]['samples_seconds'] == samples
        assert full['results'][b]['median_seconds'] == statistics.median(samples)
        results[b] = dict(samples=samples, seconds=statistics.median(samples), timing_sd=statistics.stdev(samples))
    return results


def bound_authorship(data, row, root=ROOT):
    plan = read(root, PACKET / 'toolchain.json')
    profile = next(p for p in plan['profiles'] if p['benchmark'] == row['benchmark'])
    generated = row['benchmark'] == 'revcomp'
    unchanged = row['benchmark'] == 'regexredux'
    kind = 'ai-generated' if generated else 'upstream' if unchanged else 'ai-adapted'
    refs = []
    if profile.get('upstream_source'):
        refs.append(dict(label='clx' if 'samyeyo' in profile['upstream_source'] else 'Benchmarks Game',
                         url=profile['upstream_source'], relationship='implementation'))
    source = data['files'][row['files'][0]]['code']
    for url in re.findall(r'https://[^\s]+', source[:1800]):
        if '/program/' in url and not any(r['url'] == url for r in refs):
            refs.append(dict(label='Benchmarks Game', url=url, relationship='reference implementation'))
    licenses = [dict(id='Apache-2.0', url=REPO + '/blob/main/LICENSE',
                     scope='Local modifications and authored support only', evidence='LICENSE')]
    if 'samyeyo' in (profile.get('upstream_source') or ''):
        licenses.append(dict(id='MIT', url='https://github.com/samyeyo/clx/blob/' + plan['revision'] + '/LICENSE',
                             scope='Retained clx application source', evidence=str(PACKET / 'upstream/LICENSE')))
    if any('benchmarksgame-team' in r['url'] for r in refs):
        licenses.append(dict(id='BSD-3-Clause', url='https://benchmarksgame-team.pages.debian.net/benchmarksgame/license.html',
                             scope='Earlier cited Benchmarks Game source', evidence='site/reports/benchmarks-game-license.txt'))
    return dict(schema='benchmark-authorship.v1', kind=kind,
                label='AI generated' if generated else 'Published · Benchmarks Game' if unchanged else 'AI adapted · clx / Benchmarks Game',
                source_sha256=row['files'], origin_status='suite-authored' if generated else 'cited', origin_gaps=[],
                retained_sources=[dict(source_sha256=s, url=REPO + '/blob/' + row['retained_source_revision'] + '/' + data['files'][s]['path']) for s in row['files']],
                parent_programs=[], parent_sources=[], sources=refs,
                attribution_notices=[dict(source_sha256=row['files'][0], line=n, text=line.strip().strip('- '))
                                     for n, line in enumerate(source.splitlines(), 1)
                                     if re.search(r'Original.*by|Code by|contributed by|courtesy of|Contributed by', line)],
                ai=dict(tool=None if unchanged else 'OpenAI Codex', models=[], status='not-applicable' if unchanged else 'unverified',
                        matched_source_files=[], total_source_files=len(row['files']), evidence=[]),
                license=dict(status='identified', licenses=licenses, unresolved=[]), evidence=[str(PACKET / 'toolchain.json')])


def bound_reproduction(data, row, root=ROOT):
    plan = read(root, PACKET / 'toolchain.json')
    host = read(root, PACKET / 'host.json')
    full = read(root, PACKET / 'full-v1/report.json')
    inputs = read(root, PACKET / 'input-v1/report.json')
    builds = [read(root, PACKET / name) for name in ['build-v2/report.json', 'build-libraries-v1/report.json']]
    build = [r for doc in builds for r in doc['cases'] if r['benchmark'] == row['benchmark']][-1]
    library_build = read(root, PACKET / 'library-build.json')
    samples = [r for r in full['cases'] if r['benchmark'] == row['benchmark']]
    evidence = dict(proof(root, PACKET / 'toolchain.json'), url=REPO + '/blob/main/' + str(PACKET / 'toolchain.json'))
    versions = [dict(component='clx', value='0.6.0', scope='source-bound native build', evidence=dict(evidence, field='/version')),
                dict(component='Lua', value=plan['lua_version'], scope='compiler target', evidence=dict(evidence, field='/lua_version')),
                dict(component='C++', value=plan['cxx_version'], scope='native compiler', evidence=dict(evidence, field='/cxx_version'))]
    return dict(schema='benchmark-reproduction.v1', source_sha256=row['files'], version_label='clx 0.6.0 · Lua 5.5.1', versions=versions,
                compiler_identity=dict(repository=plan['repository'], revision=plan['revision'], sha256=plan['compiler_sha256']),
                source_revision=row['retained_source_revision'], command=row['command'],
                build_commands=[dict(stage='compiler', command=plan['compiler_build']),
                                dict(stage='native libraries', command=[r['command'] for r in library_build['commands']]),
                                dict(stage='application', command=build['command'])],
                cwd=row['cwd'], environment=row['runtime_environment'], parameters=dict(n=FULL[row['benchmark']][0]),
                input_records=dict(preparation=proof(root, PACKET / 'input-v1/report.json'),
                                   inputs=[r['stdout'] for r in inputs['cases']]) if row['benchmark'] in {'revcomp', 'knucleotide', 'regexredux'} else {},
                dependencies=dict(libraries=plan['native_libraries'], pins=host['libraries'], library_build=proof(root, PACKET / 'library-build.json')),
                host=dict(hardware=host['hardware'], os=host['os'], platform=host['platform']),
                timing_boundary=row['timing_boundary'], samples=samples, output_validation=row['full_output_validation'],
                recorded_at=samples[0]['started_utc'], binary_sha256=row['binary_sha256'], evidence=[proof(root, PACKET / 'full-v1/report.json')],
                status='recorded-recipe', missing=[], replay_verified=False,
                methodology_url=REPO + '/blob/main/docs/methodology.md')


def apply(root=ROOT, *, replay=None):
    paths = ['data/benchmarks.json', 'data/languages.json', 'site/src/languages.mjs', 'data/reproducibility.json', 'data/authorship-audit.json']
    originals = {p: (root / p).read_bytes() for p in paths}
    data = json.loads(originals[paths[0]]) if replay is None else copy.deepcopy(replay)
    before = copy.deepcopy(data)
    languages = json.loads(originals[paths[1]])
    text = originals[paths[2]].decode()
    prefix, rest = text.split('export const languageMetadata = ', 1)
    module = json.loads(rest.rstrip().removesuffix(';'))
    reproduction = json.loads(originals[paths[3]])
    if replay is None:
        assert LANGUAGE not in languages['languages'] and LANGUAGE not in module
    plan = read(root, PACKET / 'toolchain.json')
    bounded = read(root, PACKET / 'bounded-all-v2/report.json')
    full = read(root, PACKET / 'full-v1/report.json')
    counts = read(root, PACKET / 'source-counts.json')
    results = validate_report(plan, bounded, full, counts, root)
    revision = __import__('subprocess').check_output(['git', 'rev-parse', SOURCE_REVISION], cwd=root, text=True).strip()
    report_proof = proof(root, PACKET / 'full-v1/report.json')
    meta = dict(key=LANGUAGE, label='Lua (clx AOT)', family='lua', platform='native', runtime='clx / Apple Clang native executable',
                execution=['aot'], typing='dynamic', style=['imperative', 'functional'], memory=['gc'],
                note='Lua compiled ahead of time through C++ with clx --fast. Dynamic Lua loading is disabled. Regex-redux uses PCRE2 JIT inside its native process.',
                sources=['https://github.com/samyeyo/clx', 'https://www.lua.org/manual/5.5/manual.html#2.5'])
    appended = []
    for bench in data['benchmarks']:
        b = bench['key']
        profile = next(p for p in plan['profiles'] if p['benchmark'] == b)
        unit = counts['units'][b]
        files, roles = [], {}
        for relative, role, loc, physical in [(profile['source'], 'application', unit['normalized_loc'], unit['physical_loc'])] + [
                (p, 'runtime-support', 218, 119) for p in profile.get('application_helpers', [])]:
            raw = (root / relative).read_bytes()
            source_hash = digest(raw)
            assert __import__('subprocess').check_output(['git', 'show', revision + ':' + relative], cwd=root) == raw
            files.append(source_hash)
            data['files'].setdefault(source_hash, dict(sha256=source_hash, name=Path(relative).name, path=relative, archive_path=relative, code=raw.decode()))
            data['archive_paths'][relative] = relative
            roles[source_hash] = dict(role=role, source_path=relative, normalized_loc=loc, physical_loc=physical, included_in_application_loc=role == 'application')
        rows = [r for r in full['cases'] if r['benchmark'] == b]
        identity = f'lua-clx-{b}-v1'
        key = b + ':' + identity
        row = dict(key=key, id=identity, receipt_key=identity, benchmark=b, language=LANGUAGE, variant='v1',
                   **results[b], loc=unit['normalized_loc'], physical_loc=unit['physical_loc'], canonical_loc=unit['normalized_loc'],
                   loc_metric='statement-normalized', files=files, file_roles=roles, native_observations=3,
                   execution_mode='aot', eligible_for_chart=True, source_work_qualified=True, full_workload_qualified=True,
                   formatted_loc=None, formatted_x=None, formatted_loc_complete=False, formatted_loc_qualified=False, formatted_loc_status='unavailable',
                   report=report_proof['path'], report_sha256=report_proof['sha256'],
                   source_report=str(PACKET / 'toolchain.json'), loc_report=str(PACKET / 'source-counts.json'),
                   source_url=REPO + '/blob/' + revision + '/' + profile['source'], retained_source_revision=revision,
                   source_link_label='Exact compiled Lua source', upstream_source_url=profile.get('upstream_source'),
                   local_adaptation=b != 'regexredux', source_provenance='Locally authored Lua composition.' if b == 'revcomp' else 'Retained published Lua application with the exact adaptations and source chain recorded in toolchain.json.',
                   command=rows[0]['command'], cwd='/private/tmp/mech-clx-20261208', runtime_environment={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', 'LANG': 'C', 'TZ': 'UTC'},
                   binary_sha256=full['binaries'][b], sample_execution_metadata=rows,
                   timing_boundary=full['timing_boundary'], timing_summary='Median of three fresh full-size native executable processes. Startup, input, full computation/output and shutdown included. Offline compilation excluded. Historical comparison cohorts preserved.',
                   full_output_validation=dict(all_three_samples_passed=True, evidence=report_proof),
                   x=unit['normalized_loc'] / bench['baseline_loc'], y=results[b]['seconds'] / bench['baseline_seconds'],
                   loc_expansions=[dict(source=unit['path'], name=Path(unit['path']).name, sha256=files[0], source_language='Lua',
                                        physical_loc=unit['physical_loc'], normalized_loc=unit['normalized_loc'],
                                        expansions=[dict(line=e['line'], units=e['units'], original=e['original'], reason=e['reason']) for e in unit['expansions']])])
        row['measured_backend'] = dict(key=LANGUAGE, execution='aot', label=meta['runtime'], verified=True,
            evidence=dict(verified=True, report=report_proof['path'], report_sha256=report_proof['sha256'], command=row['command'], source_sha256=files,
                          runtime_receipt=dict(verified=True, **report_proof, report=report_proof['path'], report_sha256=report_proof['sha256'],
                                               field='/toolchain/version', value='0.6.0', value_encoding='literal-saved-string')))
        row['authorship'] = bound_authorship(data, row, root)
        row['publication_record'] = copy.deepcopy(row)
        assert key not in data['program_inventory'] and row['seconds'] >= bench['baseline_seconds'] and row['loc'] >= bench['baseline_loc']
        data['programs'][key] = data['program_inventory'][key] = row
        bench['groups'].append(dict(language=LANGUAGE, label=meta['label'], programs=[key], fast=key, small=key, formatted_fast=None, formatted_small=None))
        reproduction['programs'][key] = bound_reproduction(data, row, root)
        appended.append(key)
    benches = [b['key'] for b in data['benchmarks']]
    lua = next(l for l in data['languages'] if l['key'] == 'lua')
    language_row = dict(key=LANGUAGE, label=meta['label'], family='lua', family_label='Lua', variant_label='clx AOT', variant_order=2,
                        color='#5965d8', timed_benchmarks=benches, source_benchmarks=benches, formatted_timed_benchmarks=[], formatted_source_benchmarks=[],
                        runtime_family=meta['platform'], runtime=meta['runtime'], execution_modes=meta['execution'], execution='AOT', typing=meta['typing'],
                        paradigms=meta['style'], memory_models=meta['memory'], classification_note=meta['note'], line_style='solid',
                        coverage_note='10/10 full workloads. Three validated complete-process samples per workload. clx 0.6.0 native compilation.',
                        **{k: lua[k] for k in ['release_year', 'release_name', 'release_source', 'release_note']})
    data['languages'].append(language_row)
    languages['languages'][LANGUAGE] = dict(meta, displayed_program_count=10, measurement_basis=[report_proof])
    languages['scope'] = f'{len(data["languages"])} measured variants; all classifications explicit.'
    module[LANGUAGE] = {k: meta[k] for k in ['platform', 'runtime', 'execution', 'typing', 'style', 'memory', 'note', 'sources']}
    aggregate = {axis: statistics.geometric_mean(data['programs'][k][axis] for k in appended) for axis in ['x', 'y']}
    data['reference_summary'].append(dict(lang=LANGUAGE, label=meta['label'], fast=aggregate, small=aggregate, measured_benchmarks=benches))
    for group in data['language_groups']:
        if group['key'] in ['dynamic', 'aot', 'functional']:
            group['languages'].append(LANGUAGE)
    data['protocol'][LANGUAGE] = full['timing_boundary']
    for path in ['full-v1/report.json', 'toolchain.json', 'source-counts.json', 'library-build.json', 'host.json']:
        relative = str(PACKET / path)
        data['archive_paths'][relative] = relative
    for section in ['programs', 'program_inventory', 'files', 'archive_paths']:
        assert all(data[section][key] == value for key, value in before[section].items()), section
    assert all(dict(new, groups=[g for g in new['groups'] if g['language'] != LANGUAGE]) == old for old, new in zip(before['benchmarks'], data['benchmarks']))
    allowed = {'programs', 'program_inventory', 'files', 'archive_paths', 'benchmarks', 'languages', 'reference_summary', 'language_groups', 'protocol'}
    assert all(data[k] == value for k, value in before.items() if k not in allowed)
    if replay is not None:
        return data
    reproduction['summary'] = dict(programs=len(reproduction['programs']), version_strings=sum(bool(r['versions']) for r in reproduction['programs'].values()),
                                    statuses=dict(collections.Counter(r['status'] for r in reproduction['programs'].values())))
    records = {key: row['authorship'] for key, row in {**data['program_inventory'], **data['programs']}.items()}
    audit = json.loads(originals[paths[4]])
    audit.update(programs=len(records), **{field: dict(collections.Counter(fn(r) for r in records.values())) for field, fn in [
        ('kinds', lambda r: r['kind']), ('license_status', lambda r: r['license']['status']), ('ai_status', lambda r: r['ai']['status']), ('origin_status', lambda r: r['origin_status'])]})
    outputs = {paths[0]: (json.dumps(data, indent=2) + '\n').encode(), paths[1]: (json.dumps(languages, indent=2) + '\n').encode(),
               paths[2]: (prefix + 'export const languageMetadata = ' + json.dumps(module, indent=2) + ';\n').encode(),
               paths[3]: (json.dumps(reproduction, ensure_ascii=False, indent=2) + '\n').encode(), paths[4]: (json.dumps(audit, indent=2) + '\n').encode()}
    for path, raw in outputs.items():
        assert (root / path).read_bytes() == originals[path]
        (root / path).write_bytes(raw)
    receipt = dict(schema='clx-catalog-admission.v1', status='APPLIED', appended_programs=appended, full_samples=30,
                   source_revision=revision, historical_data_preserved=True, benchmark_executions=0,
                   before={p: digest(v) for p, v in originals.items()}, after={p: digest(v) for p, v in outputs.items()})
    (root / PACKET / 'admission.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', required=True)
    parser.parse_args()
    apply()
