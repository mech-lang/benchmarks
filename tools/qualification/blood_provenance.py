"""Source and build records for Blood's verified native qualification packet."""
import hashlib
import re
import statistics
from functools import partial
from pathlib import Path

if __package__:
    from .blood_evidence import FULL, INPUTS, M3, PACKET, SERIES, check_m3_target, read, require
else:
    from blood_evidence import FULL, INPUTS, M3, PACKET, SERIES, check_m3_target, read, require


ROOT = Path(__file__).resolve().parents[2]
REPO = 'https://github.com/mech-lang/benchmarks'
NATIVE = PACKET / 'native-v1'
PLAN = NATIVE / 'toolchain.json'
V1_EVIDENCE_REVISION = '7d0b46fd0584260267d1ae820c5fdfd401125983'
NBODY_BASE = 'https://github.com/anomalyco/blood/blob/1783fd50c4bf9ee34ca4092cb0171060d321eae5'
NBODY_SOURCE = NBODY_BASE + '/bench/bvr/suite.blood#L979-L1064'


def proof(root, path, revision=V1_EVIDENCE_REVISION):
    return dict(path=str(path), sha256=hashlib.sha256((root / path).read_bytes()).hexdigest(),
                url=REPO + '/blob/' + revision + '/' + str(path))


def profile_for(data, row, root):
    path = Path(row['source_report'])
    require(path in (PLAN, NATIVE / 'ranked/toolchain.json', M3 / 'toolchain.json'),
            'unexpected Blood toolchain report')
    plan = read(root / path)
    name = row['variant'] + '-' + row['benchmark']
    profile = plan['profiles'][name]
    digest = profile['source_sha256']
    source = data['files'][digest]
    require((profile['variant'], profile['benchmark']) == (row['variant'], row['benchmark'])
            and row['files'] == [digest] and source['path'] == profile['source']
            and hashlib.sha256(source['code'].encode()).hexdigest() == digest,
            name + ' catalog source mismatch')
    if path.parent == M3:
        require(re.fullmatch('[0-9a-f]{40}', row['retained_source_revision'])
                and row['loc_report'] == str(M3 / 'source-counts.json'), name + ' source review')
        check_m3_target(name, profile, Path(profile['build_command'][-1]).parent)
    return name, plan, profile


def bound_authorship(data, row, root=ROOT):
    _, plan, profile = profile_for(data, row, root)
    digest = profile['source_sha256']
    upstream = profile['variant'] == 'author'
    refs, notices, licenses = [], [], []
    m3 = Path(row['source_report']).parent == M3
    evidence = [row['source_report'] if m3 else str(PLAN), str(PACKET / 'README.md')]
    parents, parent_sources = [], []
    if profile['variant'] == 'tuned':
        b = profile['benchmark']
        parent = plan['profiles']['fast-' + b]
        parents.append(f'{b}:blood-{b}-fast')
        parent_sources.append(dict(label='Earlier suite source', program_key=parents[0], relationship='local predecessor',
                                   source_sha256=parent['source_sha256'],
                                   url=REPO + '/blob/' + row['retained_source_revision'] + '/' + parent['source']))
    if upstream:
        kind, label = 'upstream', 'Published · Anomaly'
        url = profile['upstream']
        base = url.split('/benches/')[0]
        refs.append(dict(label='Anomaly', url=url, relationship='implementation'))
        evidence.append(str(PACKET / 'upstream/THIRD-PARTY-NOTICES.md'))
        licenses.extend([
            dict(id='MIT', url=base + '/LICENSE', scope='Anomaly Blood benchmark port',
                 evidence=str(PACKET / 'upstream/LICENSE')),
            dict(id='BSD-3-Clause', url='https://benchmarksgame-team.pages.debian.net/benchmarksgame/license.html',
                 scope='Benchmarks Game contributions credited by Anomaly',
                 evidence=str(PACKET / 'upstream/BSD-3-Clause.txt'))])
    else:
        adapted = profile['benchmark'] == 'nbody'
        kind, label = ('ai-adapted', 'AI adapted · Anomaly') if adapted else ('ai-generated', 'AI generated')
        if adapted:
            source = data['files'][digest]['code']
            require(NBODY_SOURCE in source, 'missing N-body attribution')
            refs.append(dict(label='Anomaly', url=NBODY_SOURCE, relationship='implementation'))
            notices.append(dict(source_sha256=digest, line=1, text=source.splitlines()[0].removeprefix('// ')))
            licenses.append(dict(id='MIT', url=NBODY_BASE + '/LICENSE', scope='Anomaly five-body kernel',
                                 evidence=str(PACKET / 'BLOOD-LICENSE.txt')))
        licenses.append(dict(id='Apache-2.0', url=REPO + '/blob/main/LICENSE',
                             scope='Local modifications' if adapted else 'Suite-authored application', evidence='LICENSE'))
    retained = REPO + '/blob/' + row['retained_source_revision'] + '/' + profile['source']
    return dict(schema='benchmark-authorship.v1', kind=kind, label=label, source_sha256=row['files'],
                origin_status='cited' if refs else 'suite-authored', origin_gaps=[],
                retained_sources=[dict(source_sha256=digest, url=retained)],
                parent_programs=parents, parent_sources=parent_sources, sources=refs, attribution_notices=notices,
                ai=dict(tool=None if upstream else 'OpenAI Codex', models=[],
                        status='not-applicable' if upstream else 'unverified',
                        matched_source_files=[], total_source_files=1, evidence=[]),
                license=dict(status='identified', licenses=licenses, unresolved=[]), evidence=evidence)


def bound_reproduction(data, row, root=ROOT):
    name, plan, profile = profile_for(data, row, root)
    ranked = row['eligible_for_chart']
    native = Path(row['source_report']).parent
    m3 = native == M3
    require(native in ((M3, NATIVE / 'ranked') if ranked else (NATIVE,)), name + ' wrong source report')
    revision = row.get('evidence_revision', row['retained_source_revision']) if m3 else V1_EVIDENCE_REVISION
    require(re.fullmatch('[0-9a-f]{40}', revision), name + ' invalid evidence revision')
    receipt = partial(proof, root, revision=revision)
    report_path = Path(row['report'])
    report = read(root / (native / ('full.json' if ranked else 'preflight.json')))
    toolchain = receipt(native / 'toolchain.json')
    require(report['toolchain_sha256'] == toolchain['sha256']
            and report['status'] == ('PASSED' if ranked else 'CORRECTNESS_ONLY')
            and row['binary_sha256'] == profile['binary_sha256'], name + ' build or run mode')
    cases = [r for r in report['cases'] if r['profile'] == name]
    matched = not m3 and ranked and row['variant'] == 'fast'
    require(report_path == (SERIES if matched else native / ('full.json' if ranked else 'preflight.json')),
            name + ' expected report')
    if matched:
        cases = [r for r in read(root / SERIES)['runs'] if r['benchmark'] == row['benchmark']]
    trials = 8 if ranked and row['variant'] in ('fast', 'tuned') else 3 if ranked else 1
    require([r['trial'] for r in cases] == list(range(1, trials + 1))
            and all(r['valid'] and r['command'] == row['command'] for r in cases), name + ' process records')
    # The one-process output check is never a timing observation.
    samples = cases if ranked else []
    require(row['samples'] == [r['elapsed_seconds'] for r in samples]
            and row['seconds'] == (statistics.median(row['samples']) if ranked else None),
            name + ' catalog timing mismatch')
    b = profile['benchmark']
    host = plan['host']
    dependencies = dict(linkage=profile['linkage'])
    build = dict(stage='application', command=profile['build_command'], cwd=profile['cwd'],
                 manifest=receipt(profile['manifest']))
    if m3:
        require(row['report_sha256'] == receipt(report_path)['sha256']
                and profile['manifest_sha256'] == build['manifest']['sha256']
                and report['timing_boundary'] == row['timing_boundary'], name + ' mismatched recipe')
        build['environment'] = profile['build_environment']
        dependencies['target_cpu_evidence'] = profile['target_cpu_evidence']
    if b == 'regexredux':
        dependencies['regex'] = dict(url=plan['repository'] + '/tree/' + plan['revision'] + '/pkg/regex',
                                     git_tree=plan['regex_tree'], workspace=receipt(PACKET / 'manifests/workspace.blood'))
    elif name in ('fast-pidigits', 'tuned-pidigits'):
        dependencies['gmp'] = dict(host['gmp'], version='6.3.0')
    elif name == 'compact-pidigits':
        dependencies['bigint'] = 'Blood standard library ' + plan['version']
    inputs = {}
    if b in INPUTS:
        path = native / 'inputs.json'
        generator = read(root / path)[INPUTS[b]]
        inputs = dict(preparation=receipt(path), command=generator['command'], inputs=[generator['stdout']])
    parameters = dict(n=FULL[b][0])
    if m3:
        label = 'FASTA input generated with N' if b in INPUTS else 'N'
        parameters['workload'] = f"{label} = {FULL[b][0]:,}"
    machine = {k:host[k] for k in ('hardware','os','platform','clang')}
    if m3:
        machine['power'] = dict(source='AC Power',low_power_mode=0)
    return dict(schema='benchmark-reproduction.v1', source_sha256=row['files'],
                version_label='Blood ' + plan['version'],
                versions=[dict(component='Blood', value=plan['version'], scope='Native compiler',
                               evidence=dict(toolchain, field='/version'))],
                compiler_identity=dict(repository=plan['repository'], revision=plan['revision'],
                                       sha256=plan['compiler_sha256'], release_url=plan['release_url'],
                                       archive_sha256=plan['archive_sha256'], version_output=plan['version_output']),
                source_revision=row['retained_source_revision'], command=row['command'],
                build_commands=[build],
                cwd=row['cwd'], environment=row['runtime_environment'], parameters=parameters,
                input_records=inputs, dependencies=dependencies,
                host=machine,
                timing_boundary=row['timing_boundary'], samples=samples, output_validation=row['full_output_validation'],
                recorded_at=samples[0]['started_utc'] if samples else None, binary_sha256=profile['binary_sha256'],
                evidence=[receipt(report_path), toolchain, receipt(native / 'bounded.json')] + ([receipt(native/'freeze.json')] if m3 else []),
                status='recorded-recipe' if ranked else 'gaps', missing=[] if ranked else ['Ranked full-process timings'],
                replay_verified=False, methodology_url=REPO + '/blob/main/docs/methodology.md')
