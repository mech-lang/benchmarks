import datetime
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

here = Path(__file__).resolve().parent
root = here.parents[2]
sys.path.insert(0, str(root/'tools/qualification'))
from lean_run import CORPUS, FULL, STDIN_BENCHES, sha
from mech_aot_run import PINS


def cases(benchmark):
    manifest = json.loads((CORPUS/'manifest.json').read_bytes())
    return [c for c in manifest['cases'] if c['benchmark'] == benchmark]


def validate(report,folder):
    assert report['completed'] and 'Futhark 1.0.1.' in report['compiler'] and report['hardware']=='Apple M3'
    assert report['inputs']==PINS and report['corpus_sha256']==sha(CORPUS/'manifest.json')
    single = list(report['programs']) == ['knucleotide-8']
    batched = list(report['programs']) == ['knucleotide-batched']
    assert report['compiler_sha256']==json.loads((folder/'fast.json').read_bytes())['compiler_sha256']
    assert report['adapter_sha256']==sha(folder/'futhark.c') and report['workers']==(1 if single else 8)
    assert report['power']=="Now drawing from 'AC Power'" and 'lowpowermode0' in ''.join(report['settings'].split('AC Power:')[-1].split())
    pins=report['source_pins']
    assert all(sha(folder/k)==v for k,v in pins.items() if (folder/k).is_file())
    assert all(k.startswith('lib/') for k in pins if not (folder/k).is_file())
    if single or batched:
        assert all(str(file.relative_to(folder)) in pins for file in (folder/'lib').rglob('*.fut'))
    controller = 'knucleotide_run.py' if single else 'knucleotide_multi.py' if batched else 'pilot.py'
    assert report['controller_sha256']==sha(folder/controller)
    assert report['build_sha256']==sha(folder/('probe_c.py' if single else 'probe.py'))
    assert report['process_sha256']==sha(root/'tools/qualification/native_process.py')
    expected=list(report['programs'])
    assert report['compiler_revision']==json.loads((folder/'dependencies.json').read_bytes())['compiler']
    assert report['trials']==3 and len(report['runs'])==len(expected)*3
    assert {k for k in pins if not k.startswith('lib/')}=={
        'futhark.c','stdlib/common.fut','stdlib/bigint-fast.fut','stdlib/regex.fut'
    } | {f'sources/{k}.fut' for k in expected}
    allrows=report['runs']
    assert [r['profile'] for r in allrows]==[n for i in range(report['trials']) for n in expected[::1 if i%2==0 else -1]]
    previous=None
    for r in allrows:
        name=r['profile'];b=name.split('-')[0]
        assert r['benchmark']==b and r['binary_sha256']==report['programs'][name]['binary_sha256']
        start,end=map(datetime.datetime.fromisoformat,[r['started_utc'],r['finished_utc']])
        assert start<end and (previous is None or start>=previous)
        previous=end
        n,ln,digest=FULL[b]
        if b=='nbody':ln,digest=26,'3e6c9ef9d26cfe312a4cd8e1b81b3f671b88fbce84de543e8c23c206a942504d'
        assert r['valid'] and r['stdout']==dict(bytes=ln,sha256=digest) and not r['stderr']['bytes']
        assert r['stdin']==('$INPUT/regex' if b=='regexredux' else '$INPUT/large' if b in STDIN_BENCHES else '/dev/null')
        assert r['exit_code']==0 and not r['timed_out'] and 0<r['elapsed_seconds']<math.inf
        assert r['command']==[f'$WORK/build/{name}/app']+([] if b in STDIN_BENCHES else [str(n)])
    for name,meta in report['programs'].items():
        assert meta['command'][1:3]==['c' if single else 'multicore','--library']
        assert {'-O3','-mcpu=apple-m3','-ffp-contract=off'} <= set(meta['link'])
        b=name.split('-')[0]
        assert sha(folder/'sources'/(name+'.fut'))==meta['source_sha256']
        assert len(meta['bounded'])==len(cases(b))
        for case,observed in zip(cases(b),meta['bounded'],strict=True):
            assert case['case']==observed['case'] and observed['passed']
            if case['expected_exit']=='nonzero':assert observed['exit']>0
            elif b!='nbody':assert observed['exit']==0 and observed['stdout_sha256']==case['expected']['sha256']
        runs=[r for r in allrows if r['profile']==name]
        assert [r['trial'] for r in runs]==list(range(1,report['trials']+1))
        print(name,statistics.median(r['elapsed_seconds'] for r in runs))
if __name__=='__main__':
    reports = ['fast.json','compact.json','knucleotide-full.json','knucleotide-batched.json']
    runs = []
    for file in reports:
        report = json.loads((here/file).read_bytes())
        validate(report,here)
        runs.extend(report['runs'])
    assert len(runs)==54 and {r['benchmark'] for r in runs}==set(FULL)-{'binarytrees'}
    original = [r for r in runs if r['profile']=='knucleotide-8']
    improved = [r for r in runs if r['profile']=='knucleotide-batched']
    assert len(original)==len(improved)==3
    assert max(r['elapsed_seconds'] for r in improved) < min(r['elapsed_seconds'] for r in original)
    assert len({r['stdout']['sha256'] for r in original+improved})==1
    diagnostic = json.loads((here/'knucleotide-optimization.json').read_bytes())
    profile = diagnostic['profile']
    assert profile['original_sha256']==original[0]['binary_sha256']
    assert sum(profile['allocator_top_frames'].values())==1181 and profile['thread_samples']==2336
    for entry in diagnostic['diagnostic_runs']:
        assert entry['valid'] and entry['exit_code']==0 and not entry['timed_out']
        if entry['profile']!='8':
            build = diagnostic['profiles'][entry['profile']]
            assert entry['binary_sha256']==build['binary_sha256'] and build['bounded_pass']==14
        if entry['n']==25000000:
            assert entry['stdout']==original[0]['stdout'] and entry['input_sha256']==PINS['large']
    runs.sort(key=lambda r:r['started_utc'])
    for left,right in zip(runs,runs[1:]):
        assert datetime.datetime.fromisoformat(left['finished_utc']) <= datetime.datetime.fromisoformat(right['started_utc'])
    diagnostics = json.loads((here/'knucleotide-diagnostics.json').read_bytes())
    for name, record in diagnostics.items():
        assert sha(here/'sources'/('knucleotide-'+name+'.fut'))==record['source_sha256']
        assert len(record['bounded'])==14 and all(o['passed'] for o in record['bounded'])
        assert all(r['binary_sha256']==record['binary_sha256'] for r in record['runs'])
    for n in (10000,100000):
        tests = [r for entry in diagnostics.values() for r in entry['runs'] if r['n']==n]
        assert len(tests)==6 and len({r['input_sha256'] for r in tests})==1
        assert len({r['output_sha256'] for r in tests})==1
    attempt = json.loads((here/'compact-timeout.json').read_bytes())
    failure = attempt['runs'][-1]
    assert failure['profile'] == 'fannkuchredux' and failure['timed_out'] and not failure['valid']
    assert failure['binary_sha256'] == attempt['programs']['fannkuchredux']['binary_sha256']
    assert sha(here/'sources/fannkuchredux.fut') == attempt['programs']['fannkuchredux']['source_sha256']
    for backend in ('c','multicore'):
        excerpt = (here/(backend+'-lifetime.txt')).read_text()
        assert excerpt.index('futrts_allocate_') < excerpt.index('lmad_copy') < excerpt.index('memblock_unref')
    assert 'Unknown type "tree"' in (here/'recursive-type.log').read_text()
    assert 'Unknown name "intrinsics.malloc"' in (here/'foreign-allocator.log').read_text()
