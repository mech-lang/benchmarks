"""Publish the source inventory or promote its exact binaries after a complete timing run."""
import argparse
import collections
import copy
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import time_normalization
from qualification.blood_evidence import M3, SERIES, validate_report
from qualification.blood_provenance import bound_authorship, bound_reproduction

PACKET = Path('experiments/blood/0.0.19')
NATIVE = PACKET / 'native-v1'
LANGUAGE = 'blood'
REPO = 'https://github.com/mech-lang/benchmarks'
SOURCE_REVISION = 'c8a5e10002d9c6c2de1a44a87d1463345da9b95a'
PREVIEW_REVISION = '79caded15d911052ca266c24794394c99ac97378'
M3_REVISION = '768852c40a5c5a3ec6a7bfa3d0cf0c0028d7818d'
LABELS = {'tuned': 'Alternative speed-oriented', 'author': 'Authors’ version', 'fast': 'Speed-oriented', 'compact': 'Compact'}
META = dict(key=LANGUAGE, label='Blood', family='blood', platform='native', runtime='Blood 0.0.19 native executable',
            execution=['aot'], typing='static', style=['imperative', 'functional'], memory=['owned', 'rc'],
            note='Blood compiles native executables and checks ownership statically. Shared handles use reference counting.',
            sources=['https://github.com/anomalyco/blood', 'https://blood-lang.org'])
LOGICAL = 'experiments/source-normalization/v2/qualification.json'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(root, relative):
    return json.loads((root / relative).read_bytes())


def proof(root, relative):
    return dict(path=str(relative), sha256=digest((root / relative).read_bytes()))


def admit_program(root, data, bench, profile, unit, result, report, evidence, ranked, m3=False):
    revision = M3_REVISION if m3 else SOURCE_REVISION
    b, variant = profile['benchmark'], profile['variant']
    name, relative = variant + '-' + b, profile['source']
    raw = (root / relative).read_bytes()
    sha = digest(raw)
    assert subprocess.check_output(['git', 'show', revision + ':' + relative], cwd=root) == raw
    assert sha == unit['sha256'] == profile['source_sha256']
    entry = dict(sha256=sha, name=Path(relative).name, path=relative, archive_path=relative, code=raw.decode())
    assert data['files'].setdefault(sha, entry) == entry
    data['archive_paths'][relative] = relative
    loc, physical = unit['normalized_loc'], unit['physical_loc']
    assert loc >= bench['baseline_loc'], 'A new size minimum needs a separate size rebase'
    role = dict(role='application', source_path=relative, normalized_loc=loc, physical_loc=physical, included_in_application_loc=True)
    if 'support_line_ranges' in unit:
        role.update(support_line_ranges=unit['support_line_ranges'], bundle_normalized_loc=unit['full_normalized_loc'],
                    support_normalized_loc=unit['support_loc'], loc_note=unit['source_specific_review'])
    rows = [r for r in report['cases'] if r['profile'] == name]
    native = M3 if m3 else NATIVE / 'ranked' if ranked else NATIVE
    if ranked and not m3 and variant == 'fast':
        rows = [r for r in read(root, SERIES)['runs'] if r['benchmark'] == b]
        evidence = proof(root, SERIES)
    identity = f'blood-{b}-{variant}'
    key = b + ':' + identity
    timing = (f'Median of {len(rows)} complete native processes on AC power. Offline compilation excluded.' if ranked else
              'One full-output check on battery power. Excluded from rankings and timing samples.')
    row = dict(key=key, id=identity, receipt_key=identity, benchmark=b, language=LANGUAGE, variant=variant,
               preview_label=LABELS[variant], **result, loc=loc, physical_loc=physical, canonical_loc=loc,
               loc_metric='statement-normalized', files=[sha], file_roles={sha: role}, native_observations=len(result['samples']),
               execution_mode='aot', eligible_for_chart=ranked, source_work_qualified=True, full_workload_qualified=ranked,
               formatted_loc=None, formatted_x=None, formatted_loc_complete=False, formatted_loc_qualified=False, formatted_loc_status='unavailable',
               report=evidence['path'], report_sha256=evidence['sha256'], source_report=str(native/'toolchain.json'),
               loc_report=str((M3 if m3 else PACKET)/'source-counts.json'), source_url=f'{REPO}/blob/{revision}/{relative}',
               retained_source_revision=revision, source_link_label='Exact compiled Blood source',
               upstream_source_url=profile.get('upstream'), local_adaptation=variant!='author' and b=='nbody',
               source_provenance='Unmodified Anomaly implementation.' if variant=='author' else
                                 'Adapted from the Blood compiler benchmark.' if b=='nbody' else 'Written for this suite with OpenAI Codex.',
               command=rows[0]['command'], cwd='$BENCHMARKS' if ranked else '/private/tmp/blood-bench-1222/suite', runtime_environment={'PATH':'/usr/bin:/bin', 'LC_ALL':'C', 'LANG':'C', 'TZ':'UTC'},
               binary_sha256=profile['binary_sha256'], sample_execution_metadata=rows if ranked else [],
               timing_boundary=report['timing_boundary'], timing_summary=timing,
               full_output_validation=dict(all_samples_passed=ranked, validated_processes=len(rows), evidence=evidence),
               x=loc/bench['baseline_loc'] if ranked else None, y=result['seconds']/bench['baseline_seconds'] if ranked else None,
               loc_expansions=[dict(source=relative, name=entry['name'], sha256=sha, source_language='Blood',
                                    physical_loc=physical, normalized_loc=loc, expansions=unit['expansions'])])
    if not ranked:
        row['exclusion_reason'] = timing
    compiler = proof(root, native/'toolchain.json')
    row['measured_backend'] = dict(key=LANGUAGE, execution='aot', label=META['runtime'], verified=True,
        evidence=dict(verified=True, report=row['report'], report_sha256=row['report_sha256'], command=row['command'], source_sha256=[sha],
                      runtime_receipt=dict(verified=True, **compiler, report=compiler['path'], report_sha256=compiler['sha256'],
                                           field='/version', value='0.0.19', value_encoding='literal-saved-string')))
    row['authorship'] = bound_authorship(data, row, root)
    row['publication_record'] = copy.deepcopy(row)
    old = data['program_inventory'].get(key)
    assert old is None or (ranked and old['seconds'] is None and old['files']==[sha] and (m3 or old['binary_sha256']==profile['binary_sha256']))
    assert key not in data['programs']
    data['program_inventory'][key] = row
    if ranked:
        data['programs'][key] = row
    return row


def apply(root=ROOT, ranked=True, *, replay=None, m3=False):
    if m3 and not ranked:
        raise ValueError("M3 requires a completed campaign")
    packet = M3 if m3 else PACKET
    paths = ['data/benchmarks.json','data/languages.json','site/src/languages.mjs','data/reproducibility.json','data/authorship-audit.json',LOGICAL]
    current = {p: (root/p).read_bytes() for p in paths}
    originals = current
    if m3 and replay is None:
        # Rebuild from the verified preview, never from an already promoted campaign.
        # Require either that preview or the exact superseded native catalog.
        previous = read(root, PACKET/'admission.json')['before']
        prior = read(root, 'experiments/mech/native-aot/20261223-07/admission.json')['after']
        if digest(current[paths[0]]) not in (prior[paths[0]], previous[paths[0]]):
            raise ValueError('Unrecognized input catalog')
        originals = {p:subprocess.check_output(['git','show',PREVIEW_REVISION+':'+p], cwd=root) for p in paths}
        if {p:digest(raw) for p,raw in originals.items()} != previous:
            raise ValueError('Native preview failed verification')
    before = json.loads(originals[paths[0]]) if replay is None else replay
    data = copy.deepcopy(before)
    languages = json.loads(originals[paths[1]])
    prefix, rest = originals[paths[2]].decode().split('export const languageMetadata = ', 1)
    module = json.loads(rest.rstrip().removesuffix(';'))
    reproduction = json.loads(originals[paths[3]])
    logical = json.loads(originals[LOGICAL])
    assert logical['catalog_sha256'] == digest(originals[paths[0]])
    assert not any(l['key']==LANGUAGE and (l['timed_benchmarks'] or not ranked) for l in data['languages'])
    native = M3 if m3 else NATIVE / 'ranked' if ranked else NATIVE
    plan = read(root, native/'toolchain.json')
    counts = read(root, packet/'source-counts.json')
    path = native / ('full.json' if ranked else 'preflight.json')
    report, evidence = read(root, path), proof(root, path)
    results = validate_report(root, ranked, m3=m3)
    appended, choices = [], {'fast': [], 'small': []}
    for bench in data['benchmarks']:
        rows = []
        for name, profile in plan['profiles'].items():
            if profile['benchmark'] != bench['key']:
                continue
            row = admit_program(root, data, bench, profile, counts['units'][name], results[name], report, evidence, ranked, m3=m3)
            key = row['key']
            rows.append(row)
            reproduction['programs'][key] = bound_reproduction(data, row, root)
            appended.append(key)
        if ranked:
            fast = min(rows, key=lambda r:(r['seconds'],r['loc']))['key']
            small = min(rows, key=lambda r:(r['loc'],r['seconds']))['key']
            choices['fast'].append(fast)
            choices['small'].append(small)
            bench['groups'].append(dict(language=LANGUAGE, label='Blood', programs=[r['key'] for r in rows], fast=fast,
                                        small=small, formatted_fast=None, formatted_small=None))
    assert len(set(appended)) == (30 if m3 else 25)
    benches = [b['key'] for b in data['benchmarks']]
    language_row = dict(key=LANGUAGE, label='Blood', family='blood', family_label='Blood', variant_label='AOT', variant_order=0,
                        color='#dc354f', timed_benchmarks=benches if ranked else [], source_benchmarks=benches,
                        formatted_timed_benchmarks=[], formatted_source_benchmarks=[], runtime_family=META['platform'], runtime=META['runtime'],
                        execution_modes=META['execution'], execution='AOT', typing=META['typing'], paradigms=META['style'],
                        memory_models=META['memory'], classification_note=META['note'], line_style='solid',
                        coverage_note='30 programs across 10 workloads, compiled for Apple M3. Eight fresh processes per speed-oriented implementation and three per compact or upstream implementation.' if m3 else
                                      '25 programs across 10 workloads. Eight fresh processes per speed-oriented implementation and three per compact or upstream implementation.' if ranked else
                                      'Each program passed one full-size output check on an Apple M3 running on battery power. These checks are excluded from rankings.',
                        release_year=2026, release_name='Blood', release_source='https://github.com/anomalyco/blood/releases/tag/v0.0.19',
                        release_note='Public pre-alpha release in 2026.')
    data['languages'] = [l for l in data['languages'] if l['key']!=LANGUAGE] + [language_row]
    languages['languages'][LANGUAGE] = dict(META, displayed_program_count=len(appended), measurement_basis=[evidence, proof(root, SERIES)] if ranked and not m3 else [evidence])
    languages['scope'] = f'{len(data["languages"])} execution variants with explicit classifications.'
    module[LANGUAGE] = {k: META[k] for k in ['platform','runtime','execution','typing','style','memory','note','sources']}
    if ranked:
        aggregates = {kind:{axis:statistics.geometric_mean(data['programs'][k][axis] for k in keys) for axis in ['x','y']}
                      for kind, keys in choices.items()}
        data['reference_summary'].append(dict(lang=LANGUAGE, label='Blood', **aggregates, measured_benchmarks=benches))
    for group in data['language_groups']:
        if group['key'] in ['aot', 'functional'] and LANGUAGE not in group['languages']:
            group['languages'].append(LANGUAGE)
    data['protocol'][LANGUAGE] = report['timing_boundary'] if ranked else language_row['coverage_note']
    if m3:
        data['protocol']['blood_m3'] = str(M3/'full.json')
        data['archive_paths'][str(M3/'freeze.json')] = str(M3/'freeze.json')
    for relative in (path, native/'toolchain.json', packet/'source-counts.json', native/'bounded.json', native/'inputs.json'):
        data['archive_paths'][str(relative)] = str(relative)
    if ranked and not m3:
        relative = SERIES
        data['archive_paths'][str(relative)] = str(relative)
    rebase = time_normalization.apply(data)
    previous = time_normalization.historical_view(data, rebase)
    for pool in ('programs','program_inventory','files','archive_paths'):
        assert all(previous[pool][k]==v for k,v in before[pool].items() if k not in appended)
    assert [r for r in previous['reference_summary'] if r['lang']!=LANGUAGE] == before['reference_summary']
    assert all(dict(new, groups=[g for g in new['groups'] if g['language']!=LANGUAGE])==old
               for old,new in zip(before['benchmarks'],previous['benchmarks']))
    if replay is not None:
        saved = read(root,packet / ('admission.json' if ranked else 'preview-admission.json'))
        assert rebase == saved['time_normalization'] and saved['programs']==appended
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
    # The Python and Julia qualification covers source/count fields only.
    logical['catalog_sha256'] = digest(outputs[paths[0]])
    outputs[LOGICAL] = (json.dumps(logical, sort_keys=True, indent=2, ensure_ascii=False)+'\n').encode()
    binding = dict(schema='logical-catalog-binding.v1', old_report_sha256=digest(originals[LOGICAL]),
                   new_report_sha256=digest(outputs[LOGICAL]), before_catalog=digest(originals[paths[0]]),
                   after_catalog=logical['catalog_sha256'], source_owners_changed=False,
                   scope='Blood is outside the unchanged Python and Julia source qualification.')
    receipt = dict(schema='blood-catalog-admission.v1', status='RANKED' if ranked else 'PREVIEW', programs=appended,
                   full_samples=sum(len(r['samples']) for r in results.values()), source_revision=M3_REVISION if m3 else SOURCE_REVISION, evidence=evidence,
                   historical_data_preserved=True, benchmark_executions=0, time_normalization=rebase,
                   before={p:digest(v) for p,v in originals.items()}, after={p:digest(v) for p,v in outputs.items()})
    prefix = '' if ranked else 'preview-'
    for name, obj in [('admission',receipt), ('logical-catalog-binding',binding)]:
        outputs[str(packet/(prefix+name+'.json'))] = (json.dumps(obj,indent=2)+'\n').encode()
    assert all((root/p).read_bytes()==v for p,v in current.items())
    for path, raw in outputs.items():
        (root/path).write_bytes(raw)
    print(receipt['status'], len(appended), 'programs', receipt['full_samples'], 'timing samples')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--preview', action='store_true', help='List unranked full-output checks separately from timing samples.')
    mode.add_argument('--apply', action='store_true', help='Publish a fully qualified native campaign.')
    parser.add_argument('--m3', action='store_true', help='Replace native results using the pinned pre-promotion catalog.')
    args = parser.parse_args()
    apply(ranked=args.apply, m3=args.m3)
