"""Build, qualify, measure and archive Blood 0.0.19 native M3 programs."""
import argparse
import fcntl
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
from pathlib import Path

import blood_run as blood
import blood_evidence as evidence
from lean_run import ROOT, FULL, now, sha, atom, one, energy_output


PACKET = blood.PACKET / 'm3-v2'
TUNED = {'fasta', 'pidigits', 'spectralnorm', 'fannkuchredux', 'binarytrees'}
TRIALS = {'fast': 8, 'tuned': 8, 'compact': 3, 'author': 3}
CPU = 'apple-m3'
BUILD_ENV = {'BLOOD_CPU': CPU}
INSPECT = blood.inspect


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def read(path):
    return json.loads(path.read_text())


def profiles():
    for variant in TRIALS:
        for bench in blood.ORDER:
            if variant == 'author' and bench not in blood.AUTHOR:
                continue
            if variant == 'tuned' and bench not in TUNED:
                continue
            name = variant + '-' + bench
            kind = 'regex' if bench == 'regexredux' else 'native'
            if variant == 'author':
                kind = name
            if bench == 'pidigits' and variant in ('fast', 'tuned'):
                kind = 'gmp'
            source = (PACKET / 'source/fast' if variant == 'tuned' else blood.PACKET / 'source' / variant)
            base = PACKET if name == 'tuned-pidigits' else blood.PACKET
            yield name, variant, bench, source / (bench + '.blood'), base / 'manifests' / (kind + '.blood')


def receipts(workspace):
    rows = []
    for path in sorted(workspace.rglob('object_receipt/*.k2g')):
        cpus = re.findall(rb'"target-cpu"="([^"]+)"', path.read_bytes())
        require(set(cpus) == {CPU.encode()}, f'{path}: unexpected CPU attributes {set(cpus)}')
        rows.append(dict(path=str(path), sha256=sha(path), matches=len(cpus)))
    require(rows, f'{workspace}: no object receipts')
    return dict(target_cpu=CPU, object_receipts=rows)


def prepare(args):
    build, output = args.build, args.output
    require(sha(args.compiler) == blood.COMPILER, 'Expected the released Blood 0.0.19 compiler')
    host = dict(hardware=INSPECT('sysctl', '-n', 'hw.model', 'machdep.cpu.brand_string', 'hw.memsize'),
                os=INSPECT('sw_vers'), platform=platform.platform(), clang=INSPECT('clang', '--version'))
    require('Apple M3' in host['hardware'], 'M3 host required')
    gmp = Path('/opt/homebrew/opt/gmp/lib/libgmp.10.dylib').resolve()
    host['gmp'] = dict(path=str(gmp), sha256=sha(gmp))
    revision = blood.RELEASE
    regex_tree = INSPECT('git', '-C', args.upstream, 'rev-parse', revision + ':pkg/regex')
    require(regex_tree == 'c87643b4f2772dbf4c928a82b9e4355684978153', 'Unexpected regex library')
    archive = subprocess.check_output(['git', '-C', args.upstream, 'archive', revision, 'pkg/regex', 'pkg/verify'])
    plan = dict(version='0.0.19', compiler=str(args.compiler), compiler_sha256=blood.COMPILER,
                version_output=INSPECT(args.compiler, '--version'), repository='https://github.com/anomalyco/blood',
                revision=revision, archive_sha256='7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128',
                release_url='https://github.com/anomalyco/blood/releases/download/v0.0.19/blood-0.0.19-macos-arm64.tar.gz',
                host=host, regex_tree=regex_tree, profiles={})
    originals = read(blood.PACKET / 'native-v1/ranked/toolchain.json')['profiles']
    build.mkdir(parents=True, exist_ok=False)
    output.mkdir(parents=True, exist_ok=False)
    for name, variant, bench, source, manifest in profiles():
        if variant != 'tuned':
            require(sha(source) == originals[name]['source_sha256']
                    and sha(manifest) == originals[name]['manifest_sha256'], name + ': original changed')
        workspace = build / 'packages' / name
        workspace.mkdir(parents=True)
        pkg = workspace
        if bench == 'regexredux':
            shutil.copy(blood.PACKET / 'manifests/workspace.blood', workspace / 'workspace.blood')
            subprocess.run(['tar', '-xf', '-', '-C', workspace], input=archive, check=True)
            pkg = workspace / 'app'
        folder = pkg if variant == 'author' else pkg / 'src'
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy(manifest, pkg / 'package.blood')
        shutil.copy(source, folder / 'main.blood')
        exe = build / name
        cmd = [str(args.compiler), 'build', '--release', '--opt', '3', '-o', str(exe)]
        log = subprocess.run(cmd, cwd=pkg, env={**{k:v for k,v in os.environ.items() if not k.startswith('BLOOD_')}, **BUILD_ENV},
                             text=True, capture_output=True, timeout=300)
        require(log.returncode == 0, name + ': ' + log.stderr + log.stdout)
        require(sha(folder / 'main.blood') == sha(source) and sha(pkg / 'package.blood') == sha(manifest),
                name + ': source or manifest changed during build')
        p = dict(benchmark=bench, variant=variant, source=str(source.relative_to(ROOT)),
                 source_sha256=sha(source), manifest=str(manifest.relative_to(ROOT)), manifest_sha256=sha(manifest),
                 cwd=str(pkg), build_command=cmd, build_output=log.stdout + log.stderr,
                 binary_sha256=sha(exe), binary_bytes=exe.stat().st_size, linkage=INSPECT('otool', '-L', exe),
                 build_environment=BUILD_ENV, target_cpu_evidence=receipts(workspace))
        if variant == 'author':
            p['upstream'] = ('https://github.com/anomalyco/blood-benchmarks/blob/' + blood.AUTHOR_REV
                             + '/benches/clbg-kernels/' + blood.AUTHOR[bench] + '/main.blood')
            p['git_blob'] = INSPECT('git', 'hash-object', source)
        plan['profiles'][name] = p
        print('built', name, len(p['target_cpu_evidence']['object_receipts']), 'M3 receipts', flush=True)
    atom(output / 'toolchain.json', plan)
    blood.bounded(plan, build, output)
    atom(output / 'freeze.json', evidence.frozen_plan(plan, now()))


def verify(args):
    build, output = args.build, args.output
    plan = read(output / 'toolchain.json')
    require(sha(plan['compiler']) == blood.COMPILER, 'Compiler changed')
    bounded = read(output / 'bounded.json')
    require(bounded['toolchain_sha256'] == sha(output / 'toolchain.json'), 'Bounded report changed')
    require(build == evidence.check_toolchain(ROOT, plan, read(PACKET/'source-counts.json'), m3=True), 'Build path')
    evidence.check_bounded(ROOT, plan['profiles'], bounded)
    freeze = read(output / 'freeze.json')
    require(freeze == evidence.frozen_plan(plan, freeze['frozen_utc']), 'Programs or trial counts changed')
    for name,p in plan['profiles'].items():
        require(sha(build/name) == p['binary_sha256'], name + ': wrong binary')
        require(receipts(build/'packages'/name) == p['target_cpu_evidence'], name + ': target changed')
    return plan


def preflight():
    state = blood.idle()
    evidence.check_environment(state, True)
    return state


def measure(args):
    build, output = args.build, args.output
    plan = verify(args)
    path = output / 'full.json'
    require('Apple M3' in INSPECT('sysctl','-n','machdep.cpu.brand_string'), 'Apple M3 required')
    preflight()
    if not (output/'inputs.json').exists():
        blood.inputs(build, output)
    inputs = read(output/'inputs.json')
    for key, expected in [('large', FULL['fasta'][1:]), ('regex', blood.REGEX_INPUT)]:
        stream = Path(inputs[key]['stdout']['path'])
        require((stream.stat().st_size, sha(stream)) == expected, key + ' input mismatch')
    pins = {k+'_sha256':sha(output/(k+'.json')) for k in ('toolchain','bounded','inputs','freeze')}
    pins['controller_sha256'] = sha(__file__)
    if path.exists():
        report = read(path)
        require(report['status']=='RUNNING' and all(report[k]==v for k,v in pins.items()), 'Cannot resume campaign')
    else:
        report = dict(schema='blood-native.v2', status='RUNNING', started_utc=now(), cases=[], results={},
                      timing_boundary='Fresh native process from launch through exit including startup, input, computation, output and shutdown. Offline compilation and output verification excluded.', **pins)
        atom(path,report)
    require(read(output/'freeze.json')['frozen_utc'] < report['started_utc'], 'Late freeze')
    done = {(r['profile'],r['trial']) for r in report['cases'] if r['valid']}
    require(len(done) == len(report['cases']), 'Duplicate or failed run')
    for variant, trials in TRIALS.items():
        for trial in range(1,trials+1):
            for b in (blood.ORDER if trial%2 else reversed(blood.ORDER)):
                name = variant + '-' + b
                p = plan['profiles'].get(name)
                if not p or (name,trial) in done:
                    continue
                require(sha(build/name)==p['binary_sha256'] and sha(ROOT/p['source'])==p['source_sha256']
                        and sha(ROOT/p['manifest'])==p['manifest_sha256'], name+' changed')
                stdin = inputs[blood.INPUTS[b]]['stdout']['path'] if b in blood.INPUTS else '/dev/null'
                cmd = [build/name] + ([] if b in blood.INPUTS else [str(FULL[b][0])])
                directory = build/'full'/name/str(trial)
                print('Starting',name,trial,flush=True)
                before = preflight()
                r = one(cmd,stdin,directory,3600)
                after = preflight()
                out = r['stdout']
                valid = r['exit_code']==0 and not r['stderr']['bytes'] and not r['timed_out']
                if b=='nbody':
                    raw = Path(out['path']).read_bytes()
                    valid &= energy_output(raw,b'-0.169075164\n-0.169059907\n')
                    r['energy'] = raw.decode('ascii')
                else:
                    valid &= (out['bytes'],out['sha256'])==FULL[b][1:]
                r.update(profile=name, trial=trial, valid=valid, environment_before=before,
                         environment_after=after, binary_sha256=p['binary_sha256'], source_sha256=p['source_sha256'])
                report['cases'].append(r)
                if not valid:
                    report['status'] = 'FAILED'
                elif trial==trials:
                    seconds = [s['elapsed_seconds'] for s in report['cases'] if s['profile']==name]
                    require(len(seconds)==trials, 'Missing trial')
                    report['results'][name] = dict(samples_seconds=seconds, median_seconds=statistics.median(seconds))
                atom(path,report)
                require(valid, name+' full output failed')
                print(len(report['cases']), name, trial, r['elapsed_seconds'], flush=True)
                if out['bytes'] > 1_000_000:
                    Path(out['path']).unlink()
    require(set(report['results'])==set(plan['profiles']) and len(report['cases'])==165, 'Incomplete run')
    report.update(status='PASSED',finished_utc=now())
    atom(path,report)


def record(args):
    build, output = args.build, args.output
    plan = verify(args)
    require(read(output/'full.json')['status']=='PASSED', 'Incomplete run')
    require(sha(output/'freeze.json')==sha(PACKET/'freeze.json'), 'Published freeze differs')
    for key in ('toolchain','bounded','inputs','full'):
        path = PACKET / (key+'.json')
        raw = (output/path.name).read_text().replace(str(build),'$BUILD').replace(plan['compiler'],'$BLOOD/blood')
        require('/private/tmp/' not in raw and '/Users/' not in raw, 'Unmapped local path')
        doc = json.loads(raw)
        for field in ('toolchain','bounded','inputs','freeze'):
            digest = field+'_sha256'
            if digest in doc:
                require(doc[digest]==sha(output/(field+'.json')), 'Mismatched '+field)
                doc[digest]=sha(PACKET/(field+'.json'))
        if path.exists():
            require(read(path)==doc, 'Conflicting publication record')
        else:
            atom(path,doc)
    results = evidence.validate_report(ROOT, True, m3=True)
    print(len(results),'programs,',sum(len(p['samples']) for p in results.values()),'samples verified')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Verification requires Python assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiler',type=Path)
    parser.add_argument('--upstream',type=Path)
    parser.add_argument('--build',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    for name,fn in [('prepare',prepare),('run',measure),('record',record)]:
        group.add_argument('--'+name,dest='action',action='store_const',const=fn)
    args = parser.parse_args()
    if args.action is prepare and not (args.compiler and args.upstream):
        parser.error('--prepare requires --compiler and --upstream')
    for key in ('compiler','upstream','build','output'):
        if getattr(args,key):
            setattr(args,key,getattr(args,key).resolve())
    with open('/tmp/mech-clbg-timing.lock','a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        args.action(args)
