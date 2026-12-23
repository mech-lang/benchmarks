"""Check the retained Blood qualification packet before importing any results."""
import hashlib
import json
import math
import re
import statistics
from datetime import datetime
from pathlib import Path

if __package__:
    from . import blood_counts as counts
    from .lean_run import FULL, energy_output, sha
else:
    import blood_counts as counts
    from lean_run import FULL, energy_output, sha


PACKET = Path('experiments/blood/0.0.19')
SERIES = PACKET / 'native-v1/20261223-03/runs.json'
INPUTS = {'knucleotide': 'large', 'revcomp': 'large', 'regexredux': 'regex'}
REGEX_INPUT = (50833411, '97197f5957a12f8a859ba7edff6d97994daa18afacd77db21fa68c6f2e447e38')
AUTHOR = {'nbody': 'nbody', 'spectralnorm': 'spectral-norm', 'mandelbrot': 'mandelbrot',
          'fannkuchredux': 'fannkuch-redux', 'binarytrees': 'binary-trees'}
AUTHOR_BASE = ('https://github.com/anomalyco/blood-benchmarks/blob/'
               'a093f1b164ce82a11b5e2d418816631dace3a19e/benches/clbg-kernels/')
EMPTY = counts.sha(b'')


def require(ok, message):
    if not ok:
        raise ValueError('Blood evidence: ' + message)


def read(path):
    return json.loads(path.read_text())


def check_toolchain(root, plan, sizes):
    names = {v + '-' + b for v in ('compact', 'fast') for b in FULL}
    names.update('author-' + b for b in AUTHOR)
    require(set(plan['profiles']) == set(sizes['units']) == names, 'expected all 25 profiles')
    require(plan['version'] == '0.0.19' and 'Apple M3' in plan['host']['hardware']
            and plan['revision'] == '2d107f137191b2c89b36998034017627a48fbf34'
            and plan['compiler_sha256'] == '32d3a8daea9302f9bef714a485a422583c6639af40398ab4aebd96c79e736ca8'
            and plan['archive_sha256'] == '7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128'
            and plan['regex_tree'] == 'c87643b4f2772dbf4c928a82b9e4355684978153',
            'wrong host, compiler or regex library')
    require(sizes['schema'] == 'blood-source-counts.v1' and sizes['rule'] == counts.RULE
            and sizes['status'] == 'REVIEWED_EXACT_SOURCES'
            and sizes['counter_sha256'] == sha(root / 'tools/qualification/blood_counts.py'),
            'unverified source counts')
    require(sha(root / PACKET / 'manifests/workspace.blood') ==
            'b23602838f9b2d01611c37b9e8a65f7a4a9ad5a717ead6213441349cbd6611f2', 'regex workspace')
    build = Path(plan['profiles']['fast-fasta']['build_command'][-1]).parent
    for name, profile in plan['profiles'].items():
        variant, b = name.split('-', 1)
        require((profile['variant'], profile['benchmark']) == (variant, b), name)
        source = PACKET / 'source' / variant / (b + '.blood')
        kind = 'regex' if b == 'regexredux' else 'gmp' if name == 'fast-pidigits' else 'native'
        manifest = PACKET / 'manifests' / ((name if variant == 'author' else kind) + '.blood')
        unit = sizes['units'][name]
        require(profile['source'] == unit['path'] == str(source)
                and profile['source_sha256'] == unit['sha256'] == sha(root / source)
                and profile['manifest'] == str(manifest) and profile['manifest_sha256'] == sha(root / manifest),
                name + ' source or manifest mismatch')
        # Recompute the complete LOC record, including the reviewed GMP exclusions.
        require(unit == counts.unit(variant, b), name + ' count mismatch')
        if variant == 'author':
            raw = (root / source).read_bytes()
            blob = hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()
            require(profile['upstream'] == AUTHOR_BASE + AUTHOR[b] + '/main.blood'
                    and profile['git_blob'] == blob, name + ' upstream source')
        exe = str(build / name)
        require(profile['build_command'] == [plan['compiler'], 'build', '--release', '--opt', '3', '-o', exe]
                and profile['build_output'].strip().endswith(' -> ' + exe)
                and profile['linkage'].startswith(exe + ':\n')
                and ('libgmp.10.dylib' in profile['linkage']) == (kind == 'gmp')
                and re.fullmatch('[0-9a-f]{64}', profile['binary_sha256']) and profile['binary_bytes'] > 0,
                name + ' build record')
        # Native binaries are local artifacts. Published reports bind the toolchain
        # digest and executable path instead of requiring a checkout of .build.
        local = root / PACKET / 'native-v1/.build' / name
        if local.exists():
            require(local.stat().st_size == profile['binary_bytes'] and sha(local) == profile['binary_sha256'],
                    name + ' changed executable')
    return build


def check_bounded(root, profiles, bounded):
    corpus = root / 'experiments/shared/bounded-corpus-v1/cases'
    manifest = corpus / 'manifest.json'
    require(bounded['status'] == 'PASSED' and bounded['corpus_sha256'] == sha(manifest), 'bounded corpus')
    cases = read(manifest)['cases']
    expected = {}
    for case in cases:
        for field in ('stdin', 'expected'):
            if case.get(field):
                ref = case[field]
                path = corpus / ref['path']
                require(path.stat().st_size == ref['bytes'] and sha(path) == ref['sha256'], str(path))
        for name, profile in profiles.items():
            if profile['benchmark'] == case['benchmark']:
                expected[name, case['case']] = case
    require(len(cases) == 149 and len(expected) == len(bounded['cases']) == 339, 'bounded coverage')
    for row in bounded['cases']:
        key = row['profile'], row['case']
        case = expected.pop(key, None)
        require(case and row['valid'] is True, 'missing, duplicate or failed case ' + str(key))
        if case['expected_exit'] == 'nonzero':
            err = f"Invalid IUPAC byte: {case['expected_invalid_byte']}\n".encode()
            require(row['exit_code'] == 1 and row['stderr'] == counts.sha(err)
                    and row['stdout'] == counts.sha(b'>r\n'), str(key))
        else:
            # All retained bounded energy outputs also matched byte for byte.
            require(row['exit_code'] == 0 and row['stderr'] == EMPTY
                    and row['stdout'] == case['expected']['sha256'], str(key))


def check_process(row, command, stdin, directory, output):
    require(row['command'] == command and row['stdin'] == stdin and row['exit_code'] == 0
            and row['timed_out'] is False and math.isfinite(row['elapsed_seconds'])
            and row['elapsed_seconds'] > 0, 'invalid process ' + str(command))
    for stream, target in [('stdout', output), ('stderr', (0, EMPTY))]:
        actual = row[stream]
        require(actual['path'] == str(directory / (stream + '.bin'))
                and (actual['bytes'], actual['sha256']) == target, str(directory) + ' ' + stream)


def check_ac(power, settings):
    ac = settings.partition('AC Power:')[2]
    require(power.splitlines()[0] == "Now drawing from 'AC Power'"
            and re.search(r'(?m)^\s*lowpowermode\s+0\s*$', ac), 'AC power with Low Power Mode off required')


def check_environment(env, ranked):
    require(env['power'].startswith("Now drawing from '"), 'missing power state')
    if ranked:
        check_ac(env['power'], env['settings'])
        require(env['competing_jobs']==[], 'competing job at a process boundary')


def validate_report(root, ranked):
    """Return per-profile measurements, separating single correctness runs from ranked samples."""
    root = Path(root)
    packet = root / PACKET
    native = packet / 'native-v1'
    if ranked:
        native /= 'ranked'
    mode = 'full' if ranked else 'preflight'
    report = read(native / (mode + '.json'))
    require(report['schema'] == 'blood-native.v1'
            and report['status'] == ('PASSED' if ranked else 'CORRECTNESS_ONLY')
            and report['controller_sha256'] == sha(root / 'tools/qualification/blood_run.py'),
            'incomplete, wrong mode or wrong controller')
    for key in ('toolchain', 'bounded', 'inputs'):
        require(report[key + '_sha256'] == sha(native / (key + '.json')), key + ' digest')
    plan, bounded, inputs = (read(native / (k + '.json')) for k in ('toolchain', 'bounded', 'inputs'))
    profiles = plan['profiles']
    build = check_toolchain(root, plan, read(packet / 'source-counts.json'))
    require(bounded['toolchain_sha256'] == report['toolchain_sha256'], 'bounded build binding')
    check_bounded(root, profiles, bounded)
    require(set(inputs) == {'large', 'regex'}, 'input inventory')
    for label, n, target in [('large', FULL['fasta'][0], FULL['fasta'][1:]),
                             ('regex', FULL['regexredux'][0], REGEX_INPUT)]:
        check_process(inputs[label], [str(build / 'fast-fasta'), str(n)], '/dev/null',
                      build / 'inputs' / label, target)

    trials = 3 if ranked else 1
    require(len(report['cases']) == len(profiles) * trials, 'trial count')
    values = {name: [] for name in profiles}
    previous = datetime.fromisoformat(report['started_utc'])
    for row in report['cases']:
        name = row['profile']
        require(name in profiles and row['valid'] is True, 'unknown or failed trial ' + name)
        trial = row['trial']
        require(trial == len(values[name]) + 1 and trial <= trials, name + ' missing or duplicate trial')
        start, end = (datetime.fromisoformat(row[k]) for k in ('started_utc', 'finished_utc'))
        require(previous <= start <= end, name + ' overlapping or reversed interval')
        previous = end
        for field in ('environment_before', 'environment_after'):
            check_environment(row[field], ranked)
        b = profiles[name]['benchmark']
        command = [str(build / name)] + ([] if b in INPUTS else [str(FULL[b][0])])
        stdin = inputs[INPUTS[b]]['stdout']['path'] if b in INPUTS else '/dev/null'
        output = FULL[b][1:]
        if b == 'nbody':
            energy = row['energy'].encode()
            require(energy_output(energy, b'-0.169075164\n-0.169059907\n'), name + ' energy')
            output = len(energy), counts.sha(energy)
        check_process(row, command, stdin, build / mode / name / str(trial), output)
        values[name].append(row['elapsed_seconds'])
    require(previous <= datetime.fromisoformat(report['finished_utc']), 'unfinished process')
    expected = {name: dict(samples_seconds=v, median_seconds=statistics.median(v))
                for name, v in values.items()} if ranked else {}
    require(report['results'] == expected, 'sample or median mismatch')
    if not ranked:
        return {name: dict(samples=[], seconds=None, timing_sd=None, preflight_seconds=v[0])
                for name, v in values.items()}
    # Use the full eight-round campaign for every speed-oriented program,
    # independently of its position in the three-round cross-check.
    matched = read(root / SERIES)
    require(matched['completed'] and matched['language'] == 'blood'
            and matched['revision'] == plan['revision'] and matched['trials_requested'] == 8
            and matched['corpus_sha256'] == bounded['corpus_sha256']
            and matched['input_pins'] == {k: r['stdout']['sha256'] for k, r in inputs.items()}
            and 'Apple M3' in matched['hardware'] and len(matched['runs']) == 80
            and matched['power_samples'] and all(e['power'].startswith("Now drawing from 'AC Power'") for e in matched['power_samples']),
            'wrong eight-round campaign')
    check_ac(matched['power'], matched['power_settings'])
    previous = datetime.fromisoformat(matched['started_utc'])
    for row in matched['runs']:
        start, end = (datetime.fromisoformat(row[k]) for k in ('started_utc', 'finished_utc'))
        require(previous <= start <= end <= datetime.fromisoformat(matched['finished_utc']), 'overlapping process')
        previous = end
    for b in FULL:
        name = 'fast-' + b
        source = profiles[name]
        selected = [r for r in matched['runs'] if r['benchmark'] == b]
        require([r['trial'] for r in selected] == list(range(1, 9)), name + ' matched campaign trials')
        check = next(r for r in report['cases'] if r['profile'] == name)
        for r in selected:
            require(r['valid'] and r['language'] == 'blood' and r['environment'] == {}
                    and r['exit_code'] == 0 and not r['timed_out'] and not r['stderr']['bytes']
                    and math.isfinite(r['elapsed_seconds']) and r['elapsed_seconds'] > 0
                    and r['source_sha256'] == source['source_sha256']
                    and r['binary_sha256'] == source['binary_sha256']
                    and r['command'] == ['$BUILD/' + name, *check['command'][1:]]
                    and r['stdin'] == ('$INPUT/' + INPUTS[b] if b in INPUTS else '/dev/null')
                    and all(r['stdout'][f] == check['stdout'][f] for f in ('bytes','sha256')),
                    name + ' eight-round evidence mismatch')
        values[name] = [r['elapsed_seconds'] for r in selected]
    return {name: dict(samples=v, seconds=statistics.median(v), timing_sd=statistics.stdev(v))
            for name, v in values.items()}
