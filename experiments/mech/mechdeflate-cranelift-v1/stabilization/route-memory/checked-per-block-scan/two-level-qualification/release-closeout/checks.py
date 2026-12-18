"""Byte-level and test inventories used at phase boundaries and by the verifier."""
import gzip
import re
import subprocess
import tarfile
from support import (AUDIT_UNIT, AUX, BUILD, DRIVERS, HERE, MECH_PIN, BENCH_PIN, Q, REVIEW, UNIT, V8, Path,
                     blob, checked, files, git, loads, read, require, retained, revision, same, sha, tree_hash)
from references import level6, check_stream

LIB = 'lib/libmechdeflate.a'
SUITES = {'focused':26,'checked-entry':113,'invocation':29,'linked':5,'packaging':7}
CONSUMERS = {'production-consumer':'production-consumer.c','bounded':'verify-scoped-public.c',
             'stack-boundary':'stack-boundary.c','boundaries':'boundaries.c'}
WORKERS = {'level6-actor':('level6-public-actor.c','level6-link-map.txt'),
           'fixture-worker':('fixture-public-worker.m','fixture-link-map.txt'),
           'silesia-worker':('silesia-public.c','silesia-link-map.txt')}


def clean_identity(p):
    for repo, pin in ((p.mech, MECH_PIN), (p.bench, BENCH_PIN)):
        git(repo, 'merge-base', '--is-ancestor', pin, 'HEAD')
        dirty = git(repo, 'status','--porcelain','--untracked-files=normal','--','.',':(exclude)target-closeout')
        require(not dirty, f'dirty checkout: {dirty[:250]}')
    same(HERE.relative_to(p.bench).name, 'release-closeout', 'tool location')
    return {'compiler':revision(p.mech), 'tooling':revision(p.bench), 'tools':files(HERE)}


def tests(log, minimum):
    raw = gzip.decompress(log.read_bytes()).decode() if log.suffix == '.gz' else log.read_text()
    result = re.findall(r'test result: ok\. (\d+) passed; 0 failed; 0 ignored;', raw)
    names = re.findall(r'^test ([\w:]+) \.\.\.',raw,re.M)
    same(result,[str(len(names))],str(log))
    require(len(set(names)) == len(names) >= minimum, f'missing/duplicate tests {log}')
    return sorted(names)


def unit(folder, identity):
    same((folder/'compiler.txt').read_text().split(),identity['compiler'],'unit source')
    same((folder/'status').read_text().strip(),'0','cargo test')
    same((folder/'command.txt').read_text().splitlines()[-1],UNIT,'unit command')
    same((folder/'boundary-status').read_text().strip(),'0','audit tests')
    same((folder/'boundary-command.txt').read_text().splitlines()[-1],AUDIT_UNIT,'audit test command')
    names = tests(folder/'output.log',4)
    for needle in ('current_entry_preserves_overlapping','byte_keys_preserve_full_vector_keys',
                   'batches_preserve_tails','declines_unsupported_group_widths'):
        require(any('grouped_histogram_'+needle in name for name in names), needle)
    return names


def cli(p):
    path = p.mech / 'target-closeout/release/mech'
    catalog = p.run / 'standard-artifacts.jsonl'
    rows = [loads(line) for line in catalog.read_bytes().splitlines()]
    require(rows[-1].get('reason') == 'build-finished' and rows[-1]['success'] is True, 'cargo failure')
    exe, = [row for row in rows if row.get('executable') == str(path)]
    require({'full_compiler','cranelift_build'} <= set(exe['features']), 'CLI features')
    libs = {name:sha(Path(name)) for r in rows if r['reason']=='compiler-artifact'
            for name in r['filenames'] if name.endswith('.rlib')}
    require(any('libmech_gpu-' in name for name in libs), 'missing GPU library')
    return dict(sha256=sha(path), catalog=sha(catalog), libraries=libs)


def compiler_checks(p, identity):
    run = p.run
    checks = run / 'regressions'
    prior = Q / 'standard-frozen-regressions'
    reports = {}
    for folder in (checks,run/'selected-checks/unit'):
        same((folder/'compiler.revision').read_text().split(),identity['compiler'],str(folder))
        for f in folder.glob('*.exit'):
            same(f.read_text().strip(),'0',str(f))
        for line in (folder/'binaries.sha256').read_text().splitlines():
            pin, path = line.split(None,1)
            checked(Path(path),pin)
    for label, minimum in SUITES.items():
        names = tests(checks/(label+'.log'),minimum)
        before = tests(prior/'regressions'/(label+'.log.gz'),minimum)
        require(set(before) <= set(names), f'{label} missing {set(before)-set(names)}')
        reports[label] = names
    selected = tests(run/'selected-checks/selected.log',44)
    require(set(selected)<=set(reports['checked-entry']), 'selected filter not included')
    require(any('limits_used_for_emission' in x for x in reports['packaging']), 'snapshot')
    same((run/'boundary.stdout').read_text().strip(),'unsafe boundary audit passed','boundary')
    same((run/'boundary-fixtures.stdout').read_text().strip(),'unsafe boundary audit fixtures passed','audit fixtures')
    seal = read(checked(V8/'sealed-v8-object-files.json',
                         '543a6829ee4f7cfb1109fc94fac40858812cef75d9a9b96516556d6434e815f7'))
    same(len(seal),12,'v8 files')
    same(read(run/'fresh-v8-digests.json'),seal,'fresh digests')
    for name, digest in seal.items():
        checked(checks/'v8-forms'/name,digest)
    neg = (run/'v8-negative.stdout').read_text()
    require(all(f+' ' in neg for f in ('incorrect read:', 'additional read:', 'equal wrong digests:')), 'v8 probes')
    reports['grouped'] = unit(run/'unit',identity)
    audit = tests(run/'unit/boundary-output.log',46)
    prior_names = set(reports['checked-entry'])
    shared = set(audit) & prior_names
    same(len(shared),31,'audit overlap')
    reports['boundary'] = sorted(set(audit)-prior_names)
    require(any(name.endswith('::owner_registry::tests::cleanup_span_tracks_sparse_holes_and_recycled_overflow')
                for name in audit),'missing inline owner cleanup coverage')
    for suffix in (
        'first_producer_requires_a_window_and_trailing_read_reserve',
        'each_producer_partition_covers_every_full_page_once',
        'alternate_route_never_reserves_scratch_and_retry_releases_every_claim',
        'failed_launch_closes_all_partial_groups_before_retry',
        'head_updates_publish_only_valid_patches_in_both_banks',
    ):
        require(any(name.endswith('::sliding_history::tests::'+suffix) for name in audit),
                'missing sliding history check '+suffix)
    for family in ('private_pages','fixed_transform','sliding_history','prefix_masks','sliding_products',
                   'production_writer','production_reads'):
        require(any('::'+family+'::' in name for name in audit),'missing audit coverage '+family)
    reports['predicates'] = tests(run/'predicates.stdout',5)
    require('production_fixed_price_visit' in reports['predicates'], 'missing pricing test')
    generated = run/'predicates'
    names = {'price','first','visit','stable','slide','block','cache','nodes','positions','terminal'}
    same({x.stem for x in generated.glob('*.mec')},names,'diagnostic sources')
    for name in names:
        record = read(generated/(name+'.command.json'))
        same(record['exit'],0,'diagnostic status')
        same(record['sha256'],sha(p.mech/'target-closeout/release/mech'),'diagnostic CLI')
        dest = generated/(name+'.diagnostic')
        manifest = read(dest/'manifest.json')
        same(manifest['backend'],'cranelift',name)
        same(manifest['producer']['compiler_sha256'],record['sha256'],'compiler of '+name)
        for file in manifest['files']:
            checked(dest/file['path'], file['sha256'])
    proof = read(run/'literal/proof-receipt.json')
    checked(run/'literal/literal-terminal-probe',proof['probe'])
    good = {'literal-quad-writer-frontier', 'frozen-level6'}
    bad = {'stale-terminal-prefix','stale-final-output','wrong-end-symbol','wrong-final-count','stale-outer-result'}
    same(set(proof['proofs']), {name+'.mec' for name in good|bad}, 'writer inputs')
    for name in good | bad:
        entry = proof['proofs'][name+'.mec']
        same(entry['decoded'],entry['source'],name)
        for form in ('source','bytecode'):
            root = run/'literal/forms'/name/form
            same((root/'exit').read_text().strip(),str(int(name in bad)),name)
            same((root/'diagnostic.o').is_file(),name in good,name)
    count = len(set().union(*reports.values()))
    same(count,sum(map(len,reports.values())),'unique Rust tests')
    return dict(unique=count,tests=reports,selected_subset=selected,audit_checked_subset=sorted(shared),v8=seal,
                writer_positive=sorted(good), writer_negative=sorted(bad))


def package(p, build):
    pkg = p.relocated
    manifest = read(pkg/'manifest.json')
    same(manifest['compiler_sha256'],build['sha256'],'package CLI')
    same(manifest['default_level'],12,'default')
    same(set(manifest['levels']),{'6','12'},'levels')
    index = files(pkg)
    same(index,files(p.package),'relocation')
    manifest_pin = index.pop('manifest.json')
    same(manifest['files_sha256'],index,'package manifest')
    archive = pkg/LIB
    same(manifest['archive_sha256'],sha(archive),'archive')
    retained(REVIEW/'manifest.json')
    old = read(REVIEW/'manifest.json')
    checked(pkg/'levels/6/source.mec',sha(p.run/'mechdeflate_level6.mec'))
    checked(pkg/'source/mechdeflate.mec',sha(p.mech/'libraries/mechdeflate/mechdeflate.mec'))
    for level, member in [('6','level6.o'),('12','program.o')]:
        row = manifest['levels'][level]
        prefix = 'levels/6/' if level=='6' else ''
        obj = 'levels/6/program.o' if prefix else 'build/program.o'
        same(row['object'],obj,'object path')
        actual = row['module']
        same(actual['sha256'],index[obj],'module')
        same(subprocess.check_output(['ar','-t',archive],text=True).splitlines().count(member),1,member)
        data = subprocess.check_output(['ar','-p',archive,member])
        same(blob(data),index[obj],'archive member '+member)
        same([actual[k] for k in ('contract_version','work_policy','transport_version')],[9,9,2],'contract')
        same(actual['symbol'],old['levels'][level]['module']['symbol'],'symbol')
        reviewed = old['levels'][level]['inputs']
        if level == '6':
            same(row['inputs'],reviewed,'reviewed Level 6 inputs')
        else:
            # Pin the complete reviewed inputs from 7ad9e1eaaf, independently
            # of the package being checked. Never learn the pin from that package.
            same(row['inputs']['limits_sha256'],reviewed['limits_sha256'],'Level 12 limits')
            same(tree_hash(row['inputs']),
                 '7099d2bb25fe36f58dbd4e3e34b4c065787f495d96356e90a8ed65d8ac889846',
                 'reviewed Level 12 source, config, limits and profiles')
        for key, file in [('config_sha256',prefix+'compiler.mcfg'),('limits_sha256',prefix+'native-compile-limits.json'),
                          ('source_sha256','levels/6/source.mec' if prefix else 'source/mechdeflate.mec')]:
            same(row['inputs'][key],index[file],file)
        for name, prof in row['inputs']['profiles'].items():
            same(prof,dict(sha256=index[name],status='resolved'),name)
        report = read(pkg/(prefix+'checked-compiler-report.json'))
        same(report['backend'],'cranelift','backend')
        attempt = report['object_attempts'][-1]
        same(attempt['status'],'emitted','checked object')
        same(attempt['checked_resources']['production_selected']['stack'],actual['native_stack_bytes'],'stack')
    same(manifest['module'],manifest['levels']['12']['module'],'default module')
    same(manifest['profiles'],manifest['levels']['12']['inputs']['profiles'],'profiles')
    tar = p.run/'mechdeflate.tar.gz'
    with tarfile.open(tar) as bundle:
        members = [f for f in bundle if not f.isdir()]
        require(all(f.isfile() for f in members),'tar non-file')
        same(len(members),len(index)+1,'tar count')
        same({f.name:blob(bundle.extractfile(f).read()) for f in members},
             {'mechdeflate/'+k:v for k,v in dict(index,**{'manifest.json':manifest_pin}).items()},'tar members')
    return dict(archive=sha(archive), manifest=manifest_pin, tarball=sha(tar), levels=manifest['levels'],
                reviewed_archive_identical=sha(archive)==old['archive_sha256'],
                reviewed_objects_identical={k:v['module']['sha256']==old['levels'][k]['module']['sha256']
                                            for k,v in manifest['levels'].items()})


def entry(path):
    return dict(path=str(path),sha256=sha(path))


def link_record(archive, binary, link_map, source, command):
    # Apple's linker can emit arbitrary bytes in unrelated symbol names.
    # Preserve them while matching the required ASCII symbols and hash the raw map.
    text = link_map.read_text(encoding='utf-8', errors='surrogateescape')
    require(text.startswith(f'# Path: {binary}\n# Arch: arm64\n'),str(binary))
    objs = dict(re.findall(r'^\[\s*(\d+)\] (.+)$', text, re.M))
    for symbol in ('mechdeflate_invoke_v1','mech_compact_mechdeflate_v2','mech_compact_mechdeflate_l6_v2'):
        index = re.search(r'^0x\w+\s+0x\w+\s+\[\s*(\d+)\] _'+symbol+'$',text,re.M)
        require(index and objs[index[1]].startswith(str(archive)+'('),f'{link_map} {symbol}')
    require(command.count(str(archive))==1 and command[-2:]==['-o',str(binary)]
            and str(source) in command and '-Wl,-map,'+str(link_map) in command, 'link command')
    return dict(candidate_archive=sha(archive),driver_sha256=sha(binary),link_map=sha(link_map),
                source=entry(source), command=command)


def bindings(p):
    drivers = p.run/'public-drivers'
    archive = p.relocated/LIB
    six = dict(archive=entry(archive),actor=entry(drivers/'level6-actor'),link_map=entry(drivers/'level6-link-map.txt'))
    twelve = dict(level=12,symbol='mechdeflate_invoke_v1',archive=entry(archive))
    for role in ('fixture','silesia'):
        twelve[role+'_worker'] = entry(drivers/(role+'-worker'))
        twelve[role+'_link_map'] = entry(drivers/(role+'-link-map.txt'))
    same(read(drivers/'level6-binding.json'),six,'level6 binding')
    same(read(drivers/'level12-binding.json'),twelve,'level12 binding')
    return {'6':six,'12':twelve}


def links(p):
    folder = p.run/'public-drivers'
    archive = p.relocated/LIB
    commands = [loads(line) for line in (p.run/'cc.jsonl').read_text().splitlines()]
    same(len(commands),len(CONSUMERS)+len(WORKERS)+2,'cc calls')
    result = {}
    for name in list(CONSUMERS)+list(WORKERS):
        if name in CONSUMERS:
            binary, link_map = p.run/name,p.run/(name+'.map')
            src = (p.mech/'libraries/mechdeflate/tests' if name=='production-consumer' else AUX)/CONSUMERS[name]
            level = [6] if name=='bounded' else [6,12]
        else:
            source, map_name = WORKERS[name]
            src, binary, link_map = DRIVERS/source, folder/name, folder/map_name
            level = [6] if name=='level6-actor' else [12]
        cmd, = [c for c in commands if c['argv'][-1] == str(binary)]
        same(cmd['exit'],0,name)
        record = link_record(archive,binary,link_map,src,cmd['argv'])
        same(cmd['output'],record['driver_sha256'],name)
        same(cmd['before'],sha(archive),'prelink')
        same(cmd['after'],sha(archive),'postlink')
        result[name] = dict(record,levels=level)
    for name in (folder/'fixture-public-abi.o',p.run/'observe.dylib'):
        cmd, = [c for c in commands if c['argv'][-1]==str(name)]
        same(cmd['exit'],0,str(name))
        checked(name,cmd['output'])
        result[name.name] = entry(name)
    return dict(links=result,bindings=bindings(p))


def functionality(p, pkg):
    frozen, streams = level6(p.level6,p.corpus)
    run = p.run
    require('Two-level public C11 consumer passed' in (run/'consumer.stdout').read_text(), 'consumer')
    expected = []
    lines = []
    for level in (6,12):
        bound = pkg['levels'][str(level)]['module']['native_stack_bytes']
        lines.append(f'level {level}, 200003 input bytes, checked native stack {bound} bytes')
        lengths = [*range(10),15,16,17,513,514,515,516,4095,4096,4097,5838,5839,5840,5999,6000,6001,
                   9999,10000,10001,32772,32773,32774,65540,65541,65542,98308,98309,98310,
                   304998,304999,305000,305001]
        expected += [f'{level} {n} {mode} ok' for n in lengths for mode in range(3)]
        expected.append(f'level {level} native {bound} thread {(bound+1048576+16383)//16384*16384}')
    same((run/'stack.stdout').read_text().splitlines(),lines,'stack')
    same((run/'cases.stdout').read_text().splitlines(),expected,'production cases')
    for name, file in [('x-ray','large-one'),('xml','large-two'),('xml','tight-budget')]:
        check_stream((run/'concurrent'/(file+'.deflate')).read_bytes(),(p.corpus/name).read_bytes(),
                     streams['silesia'][name]['mech'])
    fixture, = [r for r in frozen['fixtures'] if r['name']=='prefix-natural-131072']
    prefix = Path(fixture['prefix']).read_bytes()
    for failure in (0,1):
        data = (run/f'worker-{failure}.stdout').read_bytes()
        require(data.startswith(prefix),'worker prefix')
        check_stream(data[len(prefix):],Path(fixture['input']).read_bytes(),streams['fixtures'][fixture['name']]['mech'])
        same((run/f'worker-{failure}.stderr').read_text().strip(),f'worker_threads_created={1-failure}','worker fallback')
    return dict(cases=len(expected)-2, stack=lines, workers=[1,0], concurrent_streams=3)
