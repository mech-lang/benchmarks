"""Append-only local run records. Never resume a partially executed collection."""
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from types import SimpleNamespace
from support import (BUILD, HERE, NAMES, PHASES, Path, files, git, module, output, read, require,
                     same, sha, tree_hash, write)
from checks import (clean_identity, cli, compiler_checks, functionality, links, package, unit)
from references import frozen
from batch_v2.build import binding


def now():
    return datetime.now(timezone.utc).isoformat()


def paths(o):
    result = {}
    for name in NAMES:
        val = Path(getattr(o,name))
        require(val.is_absolute(), f'{name} must be absolute')
        result[name] = val.resolve()
    p = SimpleNamespace(**result)
    for name in ('run','package','relocated'):
        for other in NAMES:
            if other!=name:
                a,b = result[name],result[other]
                require(not a.is_relative_to(b) and not b.is_relative_to(a),f'{name} overlaps {other}')
    return p


def host():
    cpu = output('/usr/sbin/sysctl','-n','machdep.cpu.brand_string')
    same(cpu,'Apple M1','host')
    return dict(cpu=cpu,model=output('/usr/sbin/sysctl','-n','hw.model'),os=output('sw_vers'),
                platform=platform.platform(),rustc=output('rustc','+nightly-2026-03-03','-vV'),
                cargo=output('cargo','+nightly-2026-03-03','--version'),cc=output('cc','--version'),
                python=sys.version,python_sha256=sha(Path(sys.executable)),
                environment={k:os.environ.get(k) for k in ('CARGO_BUILD_JOBS','CARGO_NET_OFFLINE',
                    'CARGO_TARGET_DIR','RUSTUP_TOOLCHAIN','RUSTFLAGS','CFLAGS','SDKROOT','MACOSX_DEPLOYMENT_TARGET',
                    'CARGO_ENCODED_RUSTFLAGS','RUSTC_WRAPPER','DYLD_INSERT_LIBRARIES','PYTHONOPTIMIZE')})


def identity(p):
    return dict(paths={k:str(v) for k,v in vars(p).items()},**clean_identity(p),host=host(),
                references=frozen(p),phases=list(PHASES),schedule={'level6':21,'level12':3})


class Recorder:
    def __init__(self,p,phase):
        self.p = p
        self.phase = phase
        self.log = p.run / (phase+'.commands.json')
        self.entries = []
        require(not self.log.exists(),f'already started: {phase}')
        write(self.log,[])

    def __call__(self, name, argv, *, cwd=None, env=None, stdout=None, stderr=None):
        root = self.p.run
        dest = stdout or name+'.stdout'
        err = stderr or name+'.stderr'
        cmd = dict(name=name,argv=list(map(str,argv)),cwd=str(cwd or self.p.mech),env=env or {},
                   stdout=dest,stderr=err,start=now(),exit=None)
        self.entries.append(cmd)
        write(self.log,self.entries)
        print(cmd['start'],name,flush=True)
        with (root/dest).open('xb') as stream,(root/err).open('xb') as errors:
            rc = subprocess.run(cmd['argv'],cwd=cmd['cwd'],env=os.environ|cmd['env'],
                                stdout=stream,stderr=errors).returncode
        cmd.update(exit=rc,end=now(),stdout_sha256=sha(root/dest),stderr_sha256=sha(root/err))
        write(self.log,self.entries)
        if rc:
            raise RuntimeError(f'{name} exited {rc}, see {root/err} and {root/dest}')


def raw_index(p, phase):
    if phase in ('smoke','performance'):
        suffix = 'smoke' if phase=='smoke' else 'full'
        return {str(level):files(p.run/f'level{level}-{suffix}') for level in (6,12)}
    if phase=='compiler-checks':
        folders = ['regressions','selected-checks','literal','predicates']
        return {k:{str(f.relative_to(p.run/k)):sha(f) for f in sorted((p.run/k).rglob('*'))
                   if 'link-target' not in f.parts and f.is_file()} for k in folders}
    if phase=='build':
        cache = p.run/'cargo-cache.json'
        return {'unit':files(p.run/'unit'),'historical':files(p.run/'F'),
                'cache':sha(cache) if cache.exists() else None}
    return {'batch-v2':files(p.run/'batch-v2'),'equivalence':files(p.run/'batch-equivalence'),'cc.jsonl':sha(p.run/'cc.jsonl'),'binding':files(p.run/'public-drivers'),
            'tarball':sha(p.run/'mechdeflate.tar.gz'),
            'drivers':{k:sha(p.run/k) for k in ('production-consumer','bounded','stack-boundary','boundaries',
                                               'observe.dylib','production-consumer.map','bounded.map',
                                               'stack-boundary.map','boundaries.map')},
            'concurrent':files(p.run/'concurrent')}


def receipt(p, phase):
    return p.run/(phase+'.receipt.json')


def observation(p):
    return {'batch':binding(p.run/'batch-v2',p.relocated),'archive':sha(p.relocated/'lib/libmechdeflate.a'),'links':links(p),'references':frozen(p)}


def commands(p, phase):
    journal = p.run/(phase+'.commands.json')
    items = read(journal)
    expected = {'build':['cli'], 'compiler-checks':['regressions','selected','literal','predicates',
        'tracked','boundary','boundary-fixtures','v8','v8-negative'], 'functional':['assemble','package','relocate','consumer-link',
        'bounded-link','stack-boundary-link','boundaries-link','interpose','consumer','concurrent','stack',
        'cases','public-link','worker-0','worker-1','batch-link','batch-equivalence'], 'smoke':['level6-smoke','level12-smoke'],
        'performance':['level6-full','level12-full']}
    same([r['name'] for r in items],expected[phase],phase+' commands')
    for cmd in items:
        same(cmd['exit'],0,cmd['name'])
        for field in ('stdout','stderr'):
            same(sha(p.run/cmd[field]),cmd[field+'_sha256'],cmd['name']+' '+field)
    if phase=='build':
        same(items[0]['argv'],BUILD,'standard recipe')
    if phase=='functional':
        same(items[1]['argv'],['bash','libraries/mechdeflate/build-two-level.sh',
                               str(p.mech/'target-closeout/release/mech'),str(p.package)],'builder')
    if phase in ('smoke','performance'):
        for cmd in items:
            same('--smoke' in cmd['argv'],phase=='smoke','scope')
    return sha(journal)


def seal(p, phase, result):
    value = dict(phase=phase,identity=sha(p.run/'identity.json'),commands=commands(p,phase),
                 prior={k:sha(receipt(p,k)) for k in PHASES[:PHASES.index(phase)]},
                 files=raw_index(p,phase),result=result,completed=now())
    write(receipt(p,phase),value)


def check_receipts(p, phases):
    baseline = read(p.run/'identity.json')
    for i,phase in enumerate(phases):
        obj = read(receipt(p,phase))
        same(obj['phase'],phase,'phase')
        same(obj['identity'],sha(p.run/'identity.json'),'frozen identity')
        same(obj['prior'],{k:sha(receipt(p,k)) for k in phases[:i]},'prerequisites')
        same(commands(p,phase),obj['commands'],'command log')
        same(raw_index(p,phase),obj['files'],phase+' file inventory')
    same(baseline,identity(p),'frozen environment, inputs and commits')
    return baseline


def validate(p, phases, states):
    info = check_receipts(p,phases)
    build = read(receipt(p,'build'))['result']
    same(build,dict(cli=cli(p),grouped=unit(p.run/'unit',info)),'CLI and unit')
    if 'compiler-checks' in phases:
        same(compiler_checks(p,info),read(receipt(p,'compiler-checks'))['result'],'compiler gates')
        states['compiler']='passed'
    if 'functional' in phases:
        rec = read(receipt(p,'functional'))['result']
        actual = package(p,build['cli'])
        same(rec['package'],actual,'package')
        same(links(p),rec['drivers'],'links')
        same(rec['tests'],functionality(p,actual),'consumer results')
        same(binding(p.run/'batch-v2',p.relocated),rec['batch'],'batch actors')
        same(read(p.run/'batch-equivalence/binding.json'),rec['batch'],'worker equivalence binding')
        states['functional']='passed'
    if 'smoke' in phases:
        from campaigns import level6_result, level12_result
        snapshot = observation(p)
        for name in ('smoke','performance'):
            if name in phases:
                same(read(receipt(p,name))['result'],[snapshot]*3,'campaign boundary snapshots')
        level6_result(p,True)
        smoke = level12_result(p,True)
        same(smoke,read(p.run/'smoke-integrity.json'),'smoke observations')
        states['integrity']='failed' if smoke['zero_ticks'] else 'passed'
    return info
