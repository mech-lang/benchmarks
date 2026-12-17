"""Run one explicit phase at a time, starting with an empty run root."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import traceback
import tempfile
from support import (AUDIT_UNIT, AUX, BUILD, DRIVERS, HERE, MEASURE, NAMES, PHASES, SLICE, TOKEN, UNIT, V8,
                     checked, git, loads, read, require, revision, same, sha, write)
from checks import (CONSUMERS, LIB, cli, compiler_checks, functionality, links, package, unit)
from references import level6, unpack
from workflow import Recorder, identity, now, observation, paths, receipt, seal, validate

PYTHON = [sys.executable,'-B']


def run_unit(p,folder):
    folder.mkdir()
    env = dict(CARGO_PROFILE_TEST_DEBUG='0',CARGO_INCREMENTAL='0',CARGO_PROFILE_TEST_OPT_LEVEL='1',
               CARGO_PROFILE_TEST_CODEGEN_UNITS='64',CARGO_BUILD_JOBS='1',CARGO_NET_OFFLINE='true',
               CARGO_TARGET_DIR=str(folder.parent/'unit-target'))
    (folder/'compiler.txt').write_text('\n'.join(revision(p.mech))+'\n')
    for prefix,command in [('',UNIT),('boundary-',AUDIT_UNIT)]:
        (folder/(prefix+'command.txt')).write_text(''.join(f'{k}={v}\n' for k,v in sorted(env.items()))+command+'\n')
        with (folder/(prefix+'output.log')).open('xb') as log:
            rc = subprocess.run(command.split(),env=os.environ|env,cwd=p.mech,stdout=log,stderr=subprocess.STDOUT).returncode
        (folder/(prefix+'status')).write_text(str(rc)+'\n')
        same(rc,0,prefix+'crate target')


def cargo_cache(p, prior, current):
    """Reuse Cargo dependency objects only. Never import a completed phase."""
    require(prior.is_absolute() and prior.is_dir(), 'absolute prior run required')
    old = read(prior/'identity.json')
    same(str(prior.resolve()),old['paths']['run'],'prior run')
    changes = []
    if old['compiler'] != current['compiler']:
        # Accept a metadata-only audit update in a new run or the two
        # documented test repairs. Verify full diffs before invoking Cargo.
        require((prior/'build.receipt.json').is_file(),'completed build required across revisions')
        same(git(p.mech,'rev-parse','HEAD^'),old['compiler'][0],'cache parent')
        changes = git(p.mech,'diff','--name-only',old['compiler'][0],'HEAD').splitlines()
        if changes!=['scripts/unsafe-boundaries.allowlist']:
            same([old['compiler'][0],current['compiler'][0]],[
                '93a001f47da3f32cf5aa052266df2e1485e02650',
                'd603376835c99a419e9306e5e07ccec35bd29c9e'],'test repair commits')
            same(changes,['hosts/gpu/tests/support/checked_block_scan.rs',
                          'src/cli/commands/build_compact/config.rs'],'test-only changes')
    for key in ('host','references','schedule','phases'):
        same(old[key],current[key],'cache '+key)
    for name in set(NAMES)-{'run','package','relocated'}:
        same(old['paths'][name],current['paths'][name],name)
    command, = read(prior/'build.commands.json')
    same(command['argv'],BUILD,'cached recipe')
    same(command['cwd'],str(p.mech),'cached checkout')
    same(command['env'],{},'cached environment')
    target = p.mech/'target-closeout'
    require(target.is_dir() and not target.is_symlink(),'missing dependency cache')
    catalog = prior/'standard-artifacts.jsonl'
    libraries = {}
    for line in catalog.read_bytes().splitlines():
        row = loads(line)
        if row['reason']=='compiler-artifact':
            for name in row['filenames']:
                if name.endswith('.rlib'):
                    path = Path(name)
                    require(path.resolve().is_relative_to(target),'foreign library')
                    libraries[name] = sha(path)
    require(libraries,'empty cache')
    if (prior/'build.receipt.json').exists():
        previous = read(prior/'build.receipt.json')['result']['cli']
        same(previous['libraries'],libraries,'previous libraries')
        same(previous['catalog'],sha(catalog),'previous catalog')
        checked(target/'release/mech',previous['sha256'])
    else:
        require(command['exit'] is None and not (target/'release/mech').exists(),
                'expected interrupted build before CLI link')
    write(p.run/'cargo-cache.json',dict(origin=str(prior),identity=sha(prior/'identity.json'),
          compiler=old['compiler'],changes=changes,tooling=old['tooling'],catalog=sha(catalog),exit=command['exit'],libraries=libraries))
    return libraries


def build(p, invoke, existing, cache):
    if existing:
        require(existing.is_absolute(),'absolute path to preliminary unit receipt required')
        shutil.copytree(existing,p.run/'unit')
    else:
        run_unit(p,p.run/'unit')
    grouped = unit(p.run/'unit',{'compiler':revision(p.mech)})
    unpack(p.historical,p.run/'F')
    write(p.run/'identity.json',identity(p))
    libraries = cargo_cache(p,cache,read(p.run/'identity.json')) if cache else {}
    invoke('cli', BUILD, stdout='standard-artifacts.jsonl',stderr='standard-build.stderr')
    actual = cli(p)
    if cache:
        rows = [loads(line) for line in (p.run/'standard-artifacts.jsonl').read_bytes().splitlines()]
        artifacts = [r for r in rows if r['reason']=='compiler-artifact']
        if 'src/cli/commands/build_compact/config.rs' in read(p.run/'cargo-cache.json')['changes']:
            exe, = [r for r in artifacts if r.get('executable')==str(p.mech/'target-closeout/release/mech')]
            same(exe['fresh'], False, 'CLI relink after test repair')
        for row in artifacts:
            for name in row['filenames']:
                if row['fresh'] and name in libraries:
                    same(actual['libraries'][name],libraries[name],'cached '+name)
    return dict(cli=actual,grouped=grouped)


def compiler(p, invoke):
    catalog = p.run/'standard-artifacts.jsonl'
    invoke('regressions',PYTHON+[SLICE/'regression-harness/run-regressions.py',p.mech,
                                 p.run/'regressions','--artifacts',catalog])
    invoke('selected',PYTHON+[SLICE/'selected-work/replay.py',p.mech,catalog,p.run/'selected-checks'])
    for mode in ('literal','predicates'):
        invoke(mode,PYTHON+[HERE/'compiler.py',mode,p.mech,catalog,p.run/mode])
    # The audit prunes ./target only. Give it all tracked sources at this HEAD
    # so Cargo build-script output in ./target-closeout cannot contaminate it.
    with tempfile.TemporaryDirectory() as folder:
        invoke('tracked',['git','checkout-index','--all','--prefix='+folder+'/'])
        invoke('boundary',['bash','scripts/check-unsafe-boundaries.sh'],env={'UNSAFE_BOUNDARY_ROOT':folder})
    invoke('boundary-fixtures',['bash','scripts/test-unsafe-boundaries.sh'])
    invoke('v8',PYTHON+[V8/'record-v8.py',p.run/'regressions/v8-forms'],stdout='fresh-v8-digests.json')
    invoke('v8-negative',PYTHON+[V8/'test-verifier.py'])
    return compiler_checks(p,read(p.run/'identity.json'))


def functional(p, invoke):
    run = p.run
    lib = p.mech/'libraries/mechdeflate'
    build = read(receipt(p,'build'))['result']['cli']
    invoke('assemble',PYTHON+[lib/'assemble-level6.py'],stdout='mechdeflate_level6.mec')
    invoke('package',['bash','libraries/mechdeflate/build-two-level.sh',
                      p.mech/'target-closeout/release/mech',p.package])
    checked(p.package/'levels/6/source.mec',sha(run/'mechdeflate_level6.mec'))
    checked(p.package/'source/mechdeflate.mec',sha(lib/'mechdeflate.mec'))
    checked(p.mech/'target-closeout/release/mech',build['sha256'])
    with tarfile.open(run/'mechdeflate.tar.gz','x:gz') as bundle:
        bundle.add(p.package,arcname='mechdeflate')
    require(not p.relocated.exists() and not p.relocated.is_symlink(),'relocation exists')
    p.relocated.mkdir()
    invoke('relocate',['tar','-xzf',run/'mechdeflate.tar.gz','-C',p.relocated,'--strip-components','1'])
    pkg = package(p,build)
    archive = p.relocated/LIB
    env = dict(PATH=str(AUX)+os.pathsep+os.environ['PATH'],CLOSEOUT_CC_LOG=str(run/'cc.jsonl'),
               CLOSEOUT_ARCHIVE=str(archive),CLOSEOUT_SHA=pkg['archive'])
    flags = ['cc','-std=c11','-O2','-Wall','-Wextra','-Werror']
    for name,file in CONSUMERS.items():
        src = (lib/'tests' if name=='production-consumer' else AUX)/file
        invoke(('consumer' if name=='production-consumer' else name)+'-link',
               flags+[f'-I{p.relocated}/include',f'-I{lib}/tests',src,archive,'-liconv','-lresolv','-lz',
                      '-pthread',f'-Wl,-map,{run}/{name}.map','-o',run/name],env=env)
    invoke('interpose',flags+['-dynamiclib',AUX/'observe.c','-o',run/'observe.dylib'],env=env)
    invoke('consumer',[run/'production-consumer'])
    (run/'concurrent').mkdir()
    invoke('concurrent',[run/'bounded',p.corpus/'x-ray',p.corpus/'xml'],cwd=run/'concurrent')
    invoke('stack',[run/'stack-boundary'])
    invoke('cases',[run/'boundaries',*[pkg['levels'][k]['module']['native_stack_bytes'] for k in ('6','12')]])
    invoke('public-link',['bash',DRIVERS/'link.sh',p.relocated,pkg['archive'],run/'public-drivers'],env=env)
    drivers = links(p)
    fixture, = [r for r in level6(p.level6,p.corpus)[0]['fixtures'] if r['name']=='prefix-natural-131072']
    for failure in (0,1):
        invoke(f'worker-{failure}',[run/'public-drivers/level6-actor',fixture['input'],fixture['prefix'],
                                   fixture['capacity'],'--verify'],
               env=dict(DYLD_INSERT_LIBRARIES=str(run/'observe.dylib'),MECH_TEST_STRIPE_FAILURE=str(failure)))
    same(links(p),drivers,'links after worker tests')
    from batch_v2.build import binding
    invoke('batch-link',PYTHON+['-m','batch_v2.build',run/'batch-v2',p.relocated,
           os.environ['MECH_F_BUILD']],cwd=HERE)
    batch = binding(run/'batch-v2',p.relocated)
    invoke('batch-equivalence',PYTHON+['-m','panels.equivalence',p.fixtures,p.relocated,
           run/'batch-v2',run/'public-drivers',p.historical,run/'F',run/'batch-equivalence'],cwd=HERE)
    return dict(package=pkg,drivers=drivers,batch=batch,tests=functionality(p,pkg))


def collect(p, invoke, smoke):
    drivers = p.run/'public-drivers'
    suffix = 'smoke' if smoke else 'full'
    opts = ['--smoke'] if smoke else []
    checkpoints = [observation(p)]
    six,twelve = 'level6-'+suffix,'level12-'+suffix
    invoke(six,PYTHON+[TOKEN/'confirm.py',MEASURE,p.level6/'fixtures.json',p.level6/'silesia',
           drivers/'level6-actor',p.level6/'inputs/actors/libdeflate',p.run/six,
           '--public-binding',drivers/'level6-binding.json',*opts])
    checkpoints.append(observation(p))
    same(checkpoints[0],checkpoints[-1],'L6 identity')
    invoke(twelve,PYTHON+[HERE/'references.py',p.historical,'--binding',drivers/'level12-binding.json',
           '--fixture-stage',p.fixtures,'--prior-campaign',p.run/'F','--corpus',p.corpus,
           '--output',p.run/twelve,*opts])
    checkpoints.append(observation(p))
    same(checkpoints[0],checkpoints[-1],'L12 identity')
    if smoke:
        from campaigns import level6_result,level12_result
        level6_result(p,True)
        smoke_result = level12_result(p,True)
        write(p.run/'smoke-integrity.json',smoke_result)
        require(not smoke_result['zero_ticks'],'invalid smoke measurement')
    return checkpoints


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=PHASES)
    for name in NAMES:
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--unit-receipt',type=Path,help='Preliminary real Cargo unit run for this exact compiler')
    parser.add_argument('--cargo-cache-from',type=Path,help='Explicit prior build for Cargo dependency reuse only')
    args = parser.parse_args()
    require(not args.cargo_cache_from or args.phase=='build','cache only valid on a fresh build')
    p = paths(args)
    phase = args.phase
    os.environ['CARGO_TARGET_DIR'] = str(p.mech/'target-closeout')
    require(not any(k.startswith('MECH_PROBE_') for k in os.environ),'unexpected instrumentation')
    if phase=='verify':
        if (p.run/'verdict.json').exists():
            write(p.run/'verdict.json',dict(overall='rejected',reason='verification pending'))
        same(read(p.run/'identity.json')['paths'],{k:str(v) for k,v in vars(p).items()},'replay paths')
        os.execv(sys.executable,PYTHON+[str(HERE/'verify-release.py'),str(p.run)])
    if phase=='build':
        fresh = [p.package,p.relocated,p.run]
        if not args.cargo_cache_from:
            fresh.append(p.mech/'target-closeout')
        for folder in fresh:
            require(not folder.exists() and not folder.is_symlink(),f'refusing existing output {folder}')
        p.run.mkdir(parents=True)
    else:
        require(not args.unit_receipt,'unit receipt only valid with build')
        validate(p,PHASES[:PHASES.index(phase)],{})
    invoke = Recorder(p,phase)
    try:
        if phase=='build':
            result = build(p,invoke,args.unit_receipt,args.cargo_cache_from)
        elif phase=='compiler-checks':
            result = compiler(p,invoke)
        elif phase=='functional':
            result = functional(p,invoke)
        else:
            result = collect(p,invoke,phase=='smoke')
        same(identity(p),read(p.run/'identity.json'),'phase end')
        seal(p,phase,result)
        print(now(),phase,'complete',flush=True)
    except BaseException:
        write(p.run/(phase+'.failure.json'),dict(time=now(),error=traceback.format_exc()))
        raise


if __name__ == '__main__':
    main()
