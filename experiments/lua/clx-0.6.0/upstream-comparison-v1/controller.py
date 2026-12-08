"""Compare pinned clx defaults with the published macOS table, serially."""
from pathlib import Path
import datetime, fcntl, hashlib, json, os, re, statistics, subprocess, time

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
CAMPAIGN = HERE.parent
TOOLCHAIN = Path('/private/tmp/mech-clx-toolchain-20261208')
CLX = TOOLCHAIN / 'build/clx'
BUILD = CAMPAIGN / '.build/upstream-comparison-v1'
BENCHES = {'nbody': 100000, 'mandelbrot': 600, 'spectralnorm': 500,
           'binarytrees': 14, 'fannkuchredux': 10, 'fasta': 200000,
           'knucleotide': 20000}
REPORT = {'schema': 'clx-upstream-comparison.v1', 'status': 'RUNNING',
          'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'upstream_revision': 'f2c0c8b19c860bcad14d2cf364777f26730a0e6a',
          'runs': 10, 'warmups': 3,
          'timing_boundary': 'Fresh process launch through exit; compilation excluded; stdout captured to a regular file.',
          'published_results_platform': 'Apple A18 Pro; macOS 26.6.2; Apple clang 21.0.0; hyperfine mean of 10 runs.',
          'local_host': json.loads((CAMPAIGN / 'host.json').read_text()),
          'cases': [], 'builds': [], 'source_comparison': []}

def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def save():
    (HERE / 'report.json').write_text(json.dumps(REPORT, indent=2) + '\n')

def idle():
    names = {'cargo','rustc','rustdoc','cc','clang','clang++','clx','roc','lean',
             'leanc','lake','julia','hyperfine','luau','lua','luajit'}
    ps = subprocess.check_output(['/bin/ps','-axo','pid,comm'], text=True)
    active = [s for s in ps.splitlines()[1:] if Path(s.split(maxsplit=1)[1]).name in names]
    assert not active, active
    power = subprocess.check_output(['/usr/bin/pmset','-g','batt'], text=True)
    settings = subprocess.check_output(['/usr/bin/pmset','-g','custom'], text=True)
    assert 'AC Power' in power and re.search(r'lowpowermode\s+0',settings)
    return {'competing_processes': active, 'power': power, 'settings': settings}

def run(command, stdin='/dev/null'):
    with open(stdin,'rb') as inp, (BUILD/'stdout.tmp').open('wb') as out, (BUILD/'stderr.tmp').open('wb') as err:
        start = time.perf_counter_ns()
        proc = subprocess.Popen([str(x) for x in command], stdin=inp, stdout=out, stderr=err,
                                cwd=BUILD, env={'PATH':'/usr/bin:/bin','LC_ALL':'C','TZ':'UTC'})
        pid,status,usage = os.wait4(proc.pid,0)
        end = time.perf_counter_ns()
        proc.returncode = os.waitstatus_to_exitcode(status)
    result = {'command':[str(x) for x in command], 'stdin':str(stdin), 'pid':pid,
              'exit_code':proc.returncode, 'elapsed_seconds':(end-start)/1e9,
              'user_seconds':usage.ru_utime,'system_seconds':usage.ru_stime,
              'maximum_rss_bytes':usage.ru_maxrss,
              'stdout': {'bytes':(BUILD/'stdout.tmp').stat().st_size,'sha256':digest(BUILD/'stdout.tmp')},
              'stderr': {'bytes':(BUILD/'stderr.tmp').stat().st_size,'sha256':digest(BUILD/'stderr.tmp')}}
    assert proc.returncode == 0, result
    return result

with open('/tmp/mech-clbg-timing.lock','a+') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    REPORT['common_mutex_inode'] = os.fstat(lock.fileno()).st_ino
    REPORT['environment_before'] = idle()
    BUILD.mkdir(parents=True,exist_ok=False)
    REPORT['controller_sha256'] = digest(__file__)
    REPORT['compiler_sha256'] = digest(CLX)
    fixture = TOOLCHAIN/'benchmarks/fasta-output-20000.txt'
    (BUILD/fixture.name).symlink_to(fixture)
    REPORT['upstream_knucleotide_input'] = {'path':str(fixture),'bytes':fixture.stat().st_size,'sha256':digest(fixture)}
    docs=(TOOLCHAIN/'doc/benchmarks.md').read_text().split('### macOS ARM64')[1].split('### Windows')[0]
    data=json.loads((ROOT/'data/benchmarks.json').read_text())
    plan=json.loads((CAMPAIGN/'toolchain.json').read_text())
    for p in plan['profiles']:
        b=next(x for x in data['benchmarks'] if x['key']==p['benchmark'])
        row={'benchmark':b['key'],'clx_source_sha256':p['source_sha256'],'other_modes':{}}
        for group in b['groups']:
            if group['language'] not in {'lua','luajit'}:continue
            row['other_modes'][group['language']]={}
            for variant in ['fast','small']:
                source=data['programs'][group[variant]]
                row['other_modes'][group['language']][variant]={'program':group[variant],
                    'source_hashes':source['files'],'exact_same_application_file':p['source_sha256'] in source['files']}
        REPORT['source_comparison'].append(row)
    save()
    for b,n in BENCHES.items():
        environment=idle()
        source=CAMPAIGN/'upstream'/f'{b}.lua'
        assert re.search(r'N\s*=\s*N\s+or\s+(\d+)',source.read_text())[1] == str(n)
        binary=BUILD/b
        build=run([CLX,'--fast',source,'--output',binary])
        build.update(benchmark=b,source_sha256=digest(source),binary_sha256=digest(binary))
        REPORT['builds'].append(build)
        reference=run(['/opt/homebrew/bin/lua',source])
        stdin=fixture if b=='knucleotide' else '/dev/null'
        command=[CAMPAIGN/'.build'/b]+([] if b=='knucleotide' else [str(n)])
        page=re.search(r'\| '+b+r'\.lua \|.*?\|.*?\|.*?(\d+\.\d+)s',docs)[1]
        case={'benchmark':b,'n':n,'published_clx_mean_seconds':float(page),
              'original_source_sha256':digest(source),'original_lua_reference':reference,
              'environment':environment,'variants':{}}
        for label,cmd,inp in [('original',[binary],'/dev/null'),('suite_adaptation',command,stdin)]:
            warmups=[run(cmd,inp) for _ in range(3)]
            samples=[run(cmd,inp) for _ in range(10)]
            outputs={json.dumps(s['stdout'],sort_keys=True) for s in warmups+samples}
            case['variants'][label]={'warmups':warmups,'samples':samples,
                'mean_seconds':statistics.mean(s['elapsed_seconds'] for s in samples),
                'median_seconds':statistics.median(s['elapsed_seconds'] for s in samples),
                'stdev_seconds':statistics.stdev(s['elapsed_seconds'] for s in samples),
                'deterministic_stdout':len(outputs)==1,
                'matches_original_lua_stdout':all(s['stdout']==reference['stdout'] for s in warmups+samples)}
            if label=='original':
                assert case['variants'][label]['matches_original_lua_stdout'],case
        case['suite_to_original_ratio']=case['variants']['suite_adaptation']['mean_seconds']/case['variants']['original']['mean_seconds']
        REPORT['cases'].append(case)
        save()
        print(b,'page',page,'original',round(case['variants']['original']['mean_seconds'],6),
              'suite',round(case['variants']['suite_adaptation']['mean_seconds'],6),flush=True)
    REPORT['environment_after']=idle()
    REPORT['status']='PASSED'
    REPORT['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
