"""Build and qualify Roc 0.1.0 with serial, fresh-process workload measurements."""
import argparse
from contextlib import contextmanager
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import signal
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'experiments/roc/v0.1.0'
sys.path.insert(0, str(Path(__file__).parent))
from lean_run import FULL, CORPUS, energy_output

STDIN = {'knucleotide', 'regexredux', 'revcomp'}
BOUNDARY = ('Fresh process from immediately before launch through child exit, including runtime and platform startup, '
            'arguments/input, all computation, complete stdout to a regular file, flushing and shutdown. '
            'Interpreted runs also include source loading, parsing, type checking and interpreter preparation; '
            '--no-cache disables compilation/executable caches. Pinned package downloads, AOT builds, input generation, '
            'hashing and output validation are outside timing. No phase subtraction or measured warm-up exclusion.')


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def atom(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def pins(plan):
    assert sha(plan['compiler']) == plan['compiler_sha256'], 'Compiler bytes changed'
    expected = {p['source']:p['source_sha256'] for p in plan['profiles'] + plan.get('dependencies', [])}
    expected.update({p['path']:p['sha256'] for p in plan.get('runtime_artifacts', [])})
    for path,digest in expected.items():
        assert sha(ROOT/path)==digest, path
    return expected


def binary_directory(plan):
    return Path(plan.get('binary_directory', HERE/'.build/bin'))


def exclusions():
    return json.loads((HERE/'source-eligibility.json').read_text())['excluded']


def competitors():
    forbidden = {'cargo', 'rustc', 'rustdoc', 'clang', 'clang++', 'cc', 'cc1', 'gcc', 'zig',
                 'hyperfine', 'roc', 'lean', 'lake', 'julia', 'luau-host', 'luau-regex', 'luau-bigint'}
    rows = subprocess.check_output(['/bin/ps','-axo','pid,comm'], text=True).splitlines()[1:]
    arguments = subprocess.check_output(['/bin/ps','-ww','-axo','pid,args'], text=True).splitlines()[1:]
    commands = {int(f[0]):f[1] for line in arguments if len(f:=line.split(maxsplit=1))==2}
    busy=[]
    for line in rows:
        fields=line.split(maxsplit=1)
        if len(fields)<2 or int(fields[0])==os.getpid():continue
        executable=fields[1]
        command=commands.get(int(fields[0]),executable)
        if (Path(executable).name in forbidden or executable.startswith('/private/tmp/mech-')
                or '/private/tmp/mech-polybench' in command):
            busy.append(line.strip())
    return busy


def power():
    return {'supply':subprocess.check_output(['/usr/bin/pmset','-g','batt'],text=True),
            'settings':subprocess.check_output(['/usr/bin/pmset','-g','custom'],text=True)}


def execute(command, environment, stdin, directory, timeout):
    directory.mkdir(parents=True, exist_ok=False)
    record = dict(command=command, environment=environment, stdin=str(stdin), started_utc=now())
    done = threading.Event()
    child = [None]
    expired = [False]
    def watchdog():
        if not done.wait(timeout):
            expired[0] = True
            if child[0] is not None:
                try:
                    os.killpg(child[0], signal.SIGKILL)
                except ProcessLookupError:
                    pass
    watcher = threading.Thread(target=watchdog, daemon=True)
    watcher.start()
    try:
        with Path(stdin).open('rb') as inp, (directory/'stdout.bin').open('wb') as out, (directory/'stderr.bin').open('wb') as err:
            start = time.perf_counter_ns()
            proc = subprocess.Popen(command, cwd=ROOT, env=environment, stdin=inp,
                                    stdout=out, stderr=err, start_new_session=True)
            child[0] = proc.pid
            pid, status, usage = os.wait4(proc.pid, 0)
            finish = time.perf_counter_ns()
            proc.returncode = os.waitstatus_to_exitcode(status)
        assert pid == proc.pid
        record.update(pid=pid, exit_code=proc.returncode, elapsed_seconds=(finish-start)/1e9,
                      user_seconds=usage.ru_utime, system_seconds=usage.ru_stime,
                      maximum_rss_bytes=usage.ru_maxrss, timed_out=expired[0])
    finally:
        done.set()
        watcher.join()
    record['finished_utc'] = now()
    for name in ['stdout','stderr']:
        path=directory/(name+'.bin')
        record[name]=dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=sha(path))
    return record


def environment(plan):
    return dict(PATH='/usr/bin:/bin',HOME=os.environ['HOME'],LC_ALL='C',LANG='C',TZ='UTC',ROC_CACHE_DIR=plan['cache'])


def command(plan, profile, mode, n):
    if mode == 'aot':
        result=[str(binary_directory(plan)/profile['name'])]
    else:
        result=[plan['compiler'],'run','--opt=interpreter','--no-cache','--no-color','--jobs=1',str(ROOT/profile['source'])]
    result.extend(profile.get('mode_arguments',{}).get(mode,[]))
    if profile['benchmark'] not in STDIN:
        result.append(str(n))  # Roc passes a literal '--' through as an application argument.
    return result


@contextmanager
def timing_slot(lease=None):
    path = Path('/tmp/mech-clbg-timing.lock')
    if lease is not None:
        if not os.path.samefile(lease.fileno(), path):
            raise ValueError('Expected the shared benchmark lock')
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield lease
        return
    with path.open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield lock


def build(args,plan,lease=None):
    report=dict(schema='roc-build.v1',status='RUNNING',started_utc=now(),
                toolchain_sha256=sha(args.plan),sources=pins(plan),commands=[],artifacts={},
                controller_sha256=sha(__file__),benchmark_samples=0)
    args.output.mkdir(parents=True,exist_ok=False)
    binaries=binary_directory(plan);binaries.mkdir(parents=True,exist_ok=True)
    with timing_slot(lease) as lock:
        report['common_mutex_inode']=os.fstat(lock.fileno()).st_ino
        for profile in plan['profiles']:
            if args.programs and profile['name'] not in args.programs:continue
            assert not competitors(), 'A compiler or benchmark is already active'
            executable=binaries/profile['name']
            argv=[plan['compiler'],'build','--opt=speed','--jobs=1','--output='+str(executable),str(ROOT/profile['source'])]
            atom(args.output/'report.json',report)
            record=execute(argv,environment(plan),Path('/dev/null'),args.output/profile['name'],args.timeout)
            record['name']=profile['name'];report['commands'].append(record)
            if record['exit_code'] or record['timed_out']:
                report.update(status='BUILD_FAILED',finished_utc=now());atom(args.output/'report.json',report)
                print((ROOT/record['stderr']['path']).read_text(),flush=True)
                raise SystemExit(1)
            report['artifacts'][profile['name']]=dict(path=str(executable),sha256=sha(executable),bytes=executable.stat().st_size)
            atom(args.output/'report.json',report)
            print(profile['name'],'COMPILED',f'{record["elapsed_seconds"]:.3f}s',flush=True)
        report.update(status='COMPILED_AWAITING_CONFORMANCE',finished_utc=now(),sources_unchanged=pins(plan)==report['sources'])
        atom(args.output/'report.json',report)


def run(args,plan,lease=None):
    build_path=args.build_report
    built=json.loads(build_path.read_text())
    assert built['status']=='COMPILED_AWAITING_CONFORMANCE' and built['sources']==pins(plan)
    profiles=[p for p in plan['profiles'] if not args.programs or p['name'] in args.programs]
    assert profiles
    if args.stage=='full':
        excluded=exclusions()
        for profile in profiles:
            if profile['source_sha256'] in excluded:
                raise ValueError(excluded[profile['source_sha256']]['reason'])
    for p in profiles:
        assert sha(binary_directory(plan)/p['name'])==built['artifacts'][p['name']]['sha256']
    manifest=json.loads((CORPUS/'manifest.json').read_text())
    report=dict(schema='roc-execution.v1',status='RUNNING',stage=args.stage,started_utc=now(),
                toolchain_sha256=sha(args.plan),sources=pins(plan),cases=[],active=None,
                controller_sha256=sha(__file__),build_report=dict(path=str(build_path.relative_to(ROOT)),sha256=sha(build_path)),
                timing_boundary=BOUNDARY,benchmark_samples=0,timing_processes_serial=True,chart_admission=False,
                host=dict(hardware=subprocess.check_output(['/usr/sbin/sysctl','-n','machdep.cpu.brand_string'],text=True).strip(),
                          os=subprocess.check_output(['/usr/bin/sw_vers'],text=True),architecture=os.uname().machine))
    cases=[]
    if args.stage=='bounded':
        report['corpus_sha256']=sha(CORPUS/'manifest.json')
        for p in profiles:
            for case in manifest['cases']:
                if case['benchmark']==p['benchmark']:
                    for mode in args.modes:cases.append((p,mode,case))
    else:
        bounded=json.loads(args.bounded_report.read_text())
        assert bounded['status']=='PASSED' and bounded['sources']==report['sources']
        assert bounded['toolchain_sha256']==report['toolchain_sha256']
        for p in profiles:
            for mode in args.modes:
                actual={c['case'] for c in bounded['cases'] if c['name']==p['name'] and c['execution_mode']==mode and c['valid']}
                wanted={c['case'] for c in manifest['cases'] if c['benchmark']==p['benchmark']}
                assert actual==wanted,(p['name'],mode,'missing bounded qualification')
        report['bounded_prerequisite']=dict(path=str(args.bounded_report.relative_to(ROOT)),sha256=sha(args.bounded_report))
        work=json.loads(args.work_review.read_text())
        assert work['status']=='PASSED_SOURCE_AND_BOUNDED_ALLOCATION_REVIEW' and work['sources']==report['sources']
        report['required_work']=dict(path=str(args.work_review.relative_to(ROOT)),sha256=sha(args.work_review))
        for path in [args.input_large,args.input_regex]:
            assert path and path.is_file()
        report['input_pins']={str(p):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in [args.input_large,args.input_regex]}
        rng=random.Random(20261201)
        for number in range(1,args.samples+1):
            round_cases=[(p,mode,dict(benchmark=p['benchmark'],case='full-'+str(number),n=FULL[p['benchmark']][0],expected_exit=0)) for p in profiles for mode in args.modes]
            rng.shuffle(round_cases);cases.extend(round_cases)
    report['execution_plan']=[dict(name=p['name'],mode=mode,case=case['case'],n=case['n']) for p,mode,case in cases]
    if args.resume:
        previous=json.loads((args.output/'report.json').read_text())
        for field in ['stage','toolchain_sha256','sources','controller_sha256','build_report','timing_boundary','execution_plan']:
            assert previous[field]==report[field],('Resume inputs changed',field)
        assert previous['status']=='RUNNING' and all(c['valid'] for c in previous['cases'])
        report=previous
    else:
        args.output.mkdir(parents=True,exist_ok=False)
    with timing_slot(lease) as lock:
        report['common_mutex_inode']=os.fstat(lock.fileno()).st_ino
        for p,mode,case in cases[len(report['cases']):]:
            assert pins(plan)==report['sources']
            assert sha(binary_directory(plan)/p['name'])==built['artifacts'][p['name']]['sha256']
            busy=competitors();assert not busy,busy
            before=power();assert 'AC Power' in before['supply'] and 'lowpowermode' in before['settings']
            assert all('0' in line for line in before['settings'].splitlines() if 'lowpowermode' in line)
            if args.stage=='bounded':
                stdin=CORPUS/case['stdin']['path'];assert sha(stdin)==case['stdin']['sha256']
            else:
                stdin=(args.input_regex if p['benchmark']=='regexredux' else args.input_large) if p['benchmark'] in STDIN else Path('/dev/null')
                if p['benchmark'] in STDIN:assert sha(stdin)==report['input_pins'][str(stdin)]['sha256']
            required_output=FULL[p['benchmark']][1] or 1024
            if args.stage=='full':assert shutil.disk_usage(HERE).free>required_output+64*1024*1024,'Insufficient space for complete output'
            report['active']=dict(name=p['name'],execution_mode=mode,case=case['case']);atom(args.output/'report.json',report)
            directory=args.output/f'{len(report["cases"])+1:03d}-{p["name"]}-{case["case"]}-{mode}'
            if directory.exists():
                assert args.resume,'Existing attempt without explicit resume'
                archived=args.output/'interrupted'/str(time.time_ns())
                archived.parent.mkdir(exist_ok=True)
                shutil.move(directory,archived)
                report.setdefault('interrupted_attempts',[]).append(dict(path=str(archived.relative_to(ROOT)),reason='Controller interruption; incomplete receipt, not admitted as a timing.'))
            record=execute(command(plan,p,mode,case['n']),environment(plan),stdin,directory,args.timeout)
            output=directory/'stdout.bin'
            if args.stage=='bounded':
                if case['expected_exit']=='nonzero':
                    message=('Invalid IUPAC byte: '+str(case['expected_invalid_byte'])).encode()
                    valid=record['exit_code']==1 and output.read_bytes()==b'>r\n' and message in (directory/'stderr.bin').read_bytes()
                else:
                    expected=CORPUS/case['expected']['path'];assert sha(expected)==case['expected']['sha256']
                    if p['benchmark']=='nbody':
                        valid=record['exit_code']==0 and energy_output(output.read_bytes(),expected.read_bytes())
                    else:
                        valid=record['exit_code']==0 and sha(output)==sha(expected)
            elif p['benchmark']=='nbody':
                valid=record['exit_code']==0 and energy_output(output.read_bytes(),b'-0.169075164\n-0.169059907\n')
            else:
                valid=record['exit_code']==0 and (record['stdout']['bytes'],record['stdout']['sha256'])==tuple(FULL[p['benchmark']][1:])
            if case['expected_exit']!='nonzero':valid=valid and record['stderr']['bytes']==0
            after=power();busy=competitors()
            valid=valid and not record['timed_out'] and 'AC Power' in after['supply'] and not busy
            record.update(name=p['name'],benchmark=p['benchmark'],case=case['case'],n=case['n'],execution_mode=mode,valid=valid,
                          source_sha256=p['source_sha256'],compiler_sha256=plan['compiler_sha256'],
                          binary_sha256=built['artifacts'][p['name']]['sha256'] if mode=='aot' else plan['compiler_sha256'],
                          power_before=before,power_after=after,competitors_before=[],competitors_after=busy)
            if args.stage=='full' and record['stdout']['bytes']>1024*1024:
                record['stdout']['retention']='Complete regular file verified after exit; removed after size/SHA-256 validation to avoid duplicate large outputs.'
                output.unlink()
            atom(directory/'process.json',record)
            report['cases'].append(record);report['active']=None
            if args.stage=='full' and valid:report['benchmark_samples']+=1
            atom(args.output/'report.json',report)
            print(len(report['cases']),p['name'],case['case'],mode,'PASS' if valid else 'FAIL',f'{record["elapsed_seconds"]:.4f}s',flush=True)
            if not valid:
                report.update(status='FAILED',finished_utc=now());atom(args.output/'report.json',report)
                print((directory/'stderr.bin').read_text(errors='replace')[:3000],flush=True)
                raise SystemExit(1)
        report.update(status='PASSED',finished_utc=now(),sources_unchanged=pins(plan)==report['sources'])
        atom(args.output/'report.json',report)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',choices=['build','bounded','full'],required=True)
    parser.add_argument('--plan',type=Path,default=HERE/'toolchain.json')
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--build-report',type=Path,default=HERE/'build/report.json')
    parser.add_argument('--bounded-report',type=Path,default=HERE/'bounded/report.json')
    parser.add_argument('--work-review',type=Path,default=HERE/'required-work.json')
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--programs',nargs='+')
    parser.add_argument('--modes',nargs='+',choices=['aot','interpreter'],default=['aot','interpreter'])
    parser.add_argument('--samples',type=int,default=3)
    parser.add_argument('--timeout',type=int,default=21600)
    parser.add_argument('--input-large',type=Path)
    parser.add_argument('--input-regex',type=Path)
    args=parser.parse_args();args.output=args.output.resolve()
    for field in ['build_report','bounded_report','work_review','input_large','input_regex']:
        value=getattr(args,field)
        if value is not None:setattr(args,field,value.resolve())
    args.plan=args.plan.resolve()
    plan=json.loads(args.plan.read_text());pins(plan)
    if args.stage=='build':build(args,plan)
    else:run(args,plan)


if __name__=='__main__':main()
