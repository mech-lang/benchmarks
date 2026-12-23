"""Source and build records for Blood's verified native qualification packet."""
import hashlib
from pathlib import Path

if __package__:
    from .blood_evidence import FULL, INPUTS, PACKET, SERIES, read, require
else:
    from blood_evidence import FULL, INPUTS, PACKET, SERIES, read, require


ROOT = Path(__file__).resolve().parents[2]
REPO = 'https://github.com/mech-lang/benchmarks'
NATIVE = PACKET / 'native-v1'
PLAN = NATIVE / 'toolchain.json'
NBODY_BASE = 'https://github.com/anomalyco/blood/blob/1783fd50c4bf9ee34ca4092cb0171060d321eae5'
NBODY_SOURCE = NBODY_BASE + '/bench/bvr/suite.blood#L979-L1064'


def proof(root, path):
    return dict(path=str(path), sha256=hashlib.sha256((root / path).read_bytes()).hexdigest(),
                url=REPO + '/blob/7d0b46fd0584260267d1ae820c5fdfd401125983/' + str(path))


def profile_for(data, row, root):
    plan = read(root / row["source_report"])
    name = row['variant'] + '-' + row['benchmark']
    profile = plan['profiles'][name]
    digest = profile['source_sha256']
    source = data['files'][digest]
    require(row['files'] == [digest] and source['path'] == profile['source']
            and hashlib.sha256(source['code'].encode()).hexdigest() == digest,
            name + ' catalog source mismatch')
    return name, plan, profile


def bound_authorship(data, row, root=ROOT):
    _, _, profile = profile_for(data, row, root)
    digest = profile['source_sha256']
    upstream = profile['variant'] == 'author'
    refs, notices, licenses = [], [], []
    evidence = [str(PLAN), str(PACKET / 'README.md')]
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
                parent_programs=[], parent_sources=[], sources=refs, attribution_notices=notices,
                ai=dict(tool=None if upstream else 'OpenAI Codex', models=[],
                        status='not-applicable' if upstream else 'unverified',
                        matched_source_files=[], total_source_files=1, evidence=[]),
                license=dict(status='identified', licenses=licenses, unresolved=[]), evidence=evidence)


def bound_reproduction(data, row, root=ROOT):
    name, plan, profile = profile_for(data, row, root)
    ranked = row['eligible_for_chart']
    native = NATIVE / 'ranked' if ranked else NATIVE
    report_path = Path(row['report'])
    report = read(root / (native / ('full.json' if ranked else 'preflight.json')))
    toolchain = proof(root, native / 'toolchain.json')
    require(report['toolchain_sha256'] == toolchain['sha256']
            and report['status'] == ('PASSED' if ranked else 'CORRECTNESS_ONLY')
            and row['binary_sha256'] == profile['binary_sha256'], name + ' build or run mode')
    cases = [r for r in report['cases'] if r['profile'] == name]
    matched = ranked and row['variant'] == 'fast'
    require(report_path == (SERIES if matched else native / ('full.json' if ranked else 'preflight.json')),
            name + ' expected report')
    if matched:
        cases = [r for r in read(root / SERIES)['runs'] if r['benchmark'] == row['benchmark']]
    require([r['trial'] for r in cases] == (list(range(1, 9)) if matched else [1, 2, 3] if ranked else [1])
            and all(r['valid'] and r['command'] == row['command'] for r in cases), name + ' process records')
    # The one-process output check is never a timing observation.
    samples = cases if ranked else []
    import statistics
    require(row['samples'] == [r['elapsed_seconds'] for r in samples]
            and row['seconds'] == (statistics.median(row['samples']) if ranked else None),
            name + ' catalog timing mismatch')
    b = profile['benchmark']
    host = plan['host']
    dependencies = dict(linkage=profile['linkage'])
    if b == 'regexredux':
        dependencies['regex'] = dict(url=plan['repository'] + '/tree/' + plan['revision'] + '/pkg/regex',
                                     git_tree=plan['regex_tree'], workspace=proof(root, PACKET / 'manifests/workspace.blood'))
    elif name == 'fast-pidigits':
        dependencies['gmp'] = dict(host['gmp'], version='6.3.0')
    elif name == 'compact-pidigits':
        dependencies['bigint'] = 'Blood standard library ' + plan['version']
    inputs = {}
    if b in INPUTS:
        path = native / 'inputs.json'
        generator = read(root / path)[INPUTS[b]]
        inputs = dict(preparation=proof(root, path), command=generator['command'], inputs=[generator['stdout']])
    return dict(schema='benchmark-reproduction.v1', source_sha256=row['files'],
                version_label='Blood ' + plan['version'],
                versions=[dict(component='Blood', value=plan['version'], scope='Native compiler',
                               evidence=dict(toolchain, field='/version'))],
                compiler_identity=dict(repository=plan['repository'], revision=plan['revision'],
                                       sha256=plan['compiler_sha256'], release_url=plan['release_url'],
                                       archive_sha256=plan['archive_sha256'], version_output=plan['version_output']),
                source_revision=row['retained_source_revision'], command=row['command'],
                build_commands=[dict(stage='application', command=profile['build_command'], cwd=profile['cwd'],
                                     manifest=proof(root, profile['manifest']))],
                cwd=row['cwd'], environment=row['runtime_environment'], parameters=dict(n=FULL[b][0]),
                input_records=inputs, dependencies=dependencies,
                host={k: host[k] for k in ('hardware', 'os', 'platform', 'clang')},
                timing_boundary=row['timing_boundary'], samples=samples, output_validation=row['full_output_validation'],
                recorded_at=samples[0]['started_utc'] if samples else None, binary_sha256=profile['binary_sha256'],
                evidence=[proof(root, report_path), toolchain, proof(root, native / 'bounded.json')],
                status='recorded-recipe' if ranked else 'gaps', missing=[] if ranked else ['Ranked full-process timings'],
                replay_verified=False, methodology_url=REPO + '/blob/main/docs/methodology.md')
