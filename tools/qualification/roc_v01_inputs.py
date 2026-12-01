"""Prepare the suite's unchanged FASTA inputs outside benchmark timing."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'experiments/roc/v0.1.0'


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def main():
    out=HERE/'inputs';out.mkdir(exist_ok=False)
    binary=HERE/'.build/inputs/fasta';binary.parent.mkdir(parents=True,exist_ok=True)
    source=ROOT/'suite/applications/fasta.c'
    inputs=binary.parent
    report=dict(schema='roc-input-preparation.v1',benchmark_samples=0,status='PREPARING',
                source=dict(path=str(source.relative_to(ROOT)),sha256=sha(source)),commands=[],inputs={})
    with Path('/tmp/mech-clbg-timing.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        report['common_mutex_inode']=os.fstat(lock.fileno()).st_ino
        command=['/usr/bin/clang','-O3','-fno-fast-math','-ffp-contract=off',str(source),'-o',str(binary)]
        result=subprocess.run(command,capture_output=True,timeout=120)
        (out/'compile.stdout').write_bytes(result.stdout);(out/'compile.stderr').write_bytes(result.stderr)
        assert result.returncode==0,result.stderr
        report['commands'].append(dict(command=command,exit_code=result.returncode))
        report['generator_sha256']=sha(binary)
        report['compiler_version']=subprocess.check_output(['/usr/bin/clang','--version'],text=True)
        for n in [25000000,5000000]:
            path=inputs/f'n{n}.fasta';assert shutil.disk_usage(inputs).free>n*11+64*1024*1024
            start=time.perf_counter()
            with path.open('wb') as stream:
                result=subprocess.run([str(binary),str(n)],stdout=stream,stderr=subprocess.PIPE,timeout=180)
            assert result.returncode==0 and not result.stderr
            record=dict(path=str(path),n=n,bytes=path.stat().st_size,sha256=sha(path),preparation_seconds=time.perf_counter()-start)
            if n==25000000:assert record['sha256']=='3fcf4f78104c8a65ef210fe1d469f4e473456c791225f2f1f9114f4986aa09fa'
            report['inputs'][str(n)]=record
            print(n,record['bytes'],record['sha256'],flush=True)
        report['status']='PREPARED'
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
