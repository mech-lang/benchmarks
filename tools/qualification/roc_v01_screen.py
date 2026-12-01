"""Compare verified Roc interpreter implementations on identical screening inputs."""
import argparse
import json
import os
import random
import statistics
import subprocess
import time
from pathlib import Path

import roc_v01 as r
from roc_v01_interpreted import layout


SIZES = dict(binarytrees=15, nbody=60000, mandelbrot=512, spectralnorm=250,
             fasta=150000, revcomp=150000, knucleotide=50000, fannkuchredux=9,
             pidigits=300, regexredux=50000)


class RunnerBusy(RuntimeError):
    """The shared machine is unavailable for a valid timing observation."""


def read(path):
    return json.loads(path.read_text())


def full_power(power):
    return ('AC Power' in power['supply'] and
            all(line.split()[-1]=='0' for line in power['settings'].splitlines() if 'lowpowermode' in line))


def screen(benchmark, folders, *, rounds=3):
    n = SIZES[benchmark]
    out = r.HERE/'interpreter-screen'/benchmark
    out.mkdir(exist_ok=True, parents=True)
    path = out/'report.json'
    work = r.HERE/'.build/interpreter-screen'/benchmark
    work.mkdir(exist_ok=True, parents=True)
    base = read(r.HERE/'toolchain.json')
    base_profile = next(p for p in base['profiles'] if p['name']==benchmark)
    reference = r.binary_directory(base)/benchmark
    assert r.sha(reference)==read(r.HERE/'build/report.json')['artifacts'][benchmark]['sha256']
    with r.timing_slot() as lock:
        report = read(path) if path.exists() else dict(schema='roc-interpreter-screen.v1',workload=benchmark,n=n,
            benchmark_samples=0,use='Select full-input interpreter challengers.',reference_binary_sha256=r.sha(reference),
            compiler_sha256=base['compiler_sha256'],rounds=rounds,shuffle_seed=20261201,programs={})
        assert report['n']==n and report['compiler_sha256']==base['compiler_sha256'] and report['rounds']==rounds
        if r.competitors():
            raise RunnerBusy('Another compiler or workload is active')
        stdin = Path('/dev/null')
        if benchmark in r.STDIN:
            stdin = work/'input.fasta'
            if not stdin.exists():
                with stdin.open('wb') as output:
                    subprocess.run([r.HERE/'.build/inputs/fasta',str(n)],stdout=output,check=True)
            report['input_sha256']=r.sha(stdin)
        expected = work/'expected.bin'
        with stdin.open('rb') as input_file,expected.open('wb') as output_file:
            subprocess.run(r.command(base,base_profile,'aot',n),stdin=input_file,stdout=output_file,
                           stderr=subprocess.PIPE,check=True,env=r.environment(base))
        report['expected_sha256']=r.sha(expected)
        pool=[]
        for folder in folders:
            plan_path,proof_folder,_=layout(folder)
            plan=read(plan_path)
            profile=next(p for p in plan['profiles'] if p['name']==folder.name)
            assert profile['benchmark']==benchmark
            if profile['source_sha256'] in r.exclusions():
                continue
            proof=read(proof_folder/'required-work.json')
            assert proof['status']=='PASSED_SOURCE_AND_BOUNDED_ALLOCATION_REVIEW' and proof['sources']==r.pins(plan)
            record=report['programs'].setdefault(profile['name'],dict(source=profile['source'],source_sha256=profile['source_sha256'],
                plan=str(plan_path.relative_to(r.ROOT)),plan_sha256=r.sha(plan_path),trials=[]))
            assert record['plan_sha256']==r.sha(plan_path) and record['source_sha256']==profile['source_sha256']
            pool.append((plan,profile,record))
        rng=random.Random(20261201)
        for trial in range(rounds):
            rng.shuffle(pool)
            for plan,profile,rec in pool:
                if len(rec['trials'])>trial or rec.get('failed'):
                    continue
                power=r.power()
                if r.competitors() or not full_power(power):
                    raise RunnerBusy('Screening machine is busy or on reduced power')
                directory=work/f"{profile['name']}-{time.time_ns()}"
                obs=r.execute(r.command(plan,profile,'interpreter',n),r.environment(plan),stdin,directory,600)
                out_hash=obs['stdout']['sha256']
                valid=out_hash==report['expected_sha256']
                if benchmark=='nbody':
                    valid=r.energy_output((directory/'stdout.bin').read_bytes(),expected.read_bytes())
                busy=r.competitors()
                if busy or not full_power(r.power()):
                    raise RunnerBusy(f'Screening conditions changed, competing processes: {busy}')
                valid=valid and obs['exit_code']==0 and not obs['timed_out'] and obs['stderr']['bytes']==0
                result={k:obs[k] for k in ('started_utc','finished_utc','elapsed_seconds','command','exit_code','timed_out')}
                result.update(valid=valid,stdout_sha256=out_hash,stdout_bytes=obs['stdout']['bytes'])
                if valid:
                    rec['trials'].append(result)
                    if len(rec['trials'])==rounds:
                        rec['median_seconds']=statistics.median(c['elapsed_seconds'] for c in rec['trials'])
                else:
                    rec['failed']=result
                if valid and obs['stdout']['bytes']>1024*1024:
                    (directory/'stdout.bin').unlink()
                r.atom(path,report)
                print(profile['name'],f"{obs['elapsed_seconds']:.4f}s", 'pass' if valid else 'failed',flush=True)
        report['mutex_inode']=os.fstat(lock.fileno()).st_ino
        r.atom(path,report)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('benchmark',choices=SIZES)
    parser.add_argument('candidates',nargs='+')
    args=parser.parse_args()
    screen(args.benchmark,[r.HERE/'candidates'/n for n in args.candidates])


if __name__=='__main__':
    main()
