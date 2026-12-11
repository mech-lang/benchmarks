"""Check which implementation the archived Level 6 dispatcher selected. No timings."""
import json, sys, tarfile, subprocess, re, io, struct
from hashlib import sha256
from pathlib import Path

level6, ref, out = map(Path, sys.argv[1:])
def read(p): return json.loads(p.read_bytes())
def digest(p): return sha256(p.read_bytes()).hexdigest()

six = ref / 'level6/inputs'
pins = read(level6 / 'final-parallel/pins.json')['file_sha256']
sources = level6 / 'quality-fixtures/silesia-throughput/search-diagnostics/token-packets'
summary = read(sources / 'build-summary.json')
retained = summary['runs']['retained']
build = retained['build']
assert retained['compile_args'] == ['--lazy', '--dispatch']
files = ['actors/mech/worker','actors/mech/libprobe_fixture.dylib','actors/mech/libfrozen_fixture.dylib',
         'serial-parent/program.o','serial-parent/worker','inputs/fixtures-as-measured.json','inputs/silesia-corpus.json']
for name in files:
    assert digest(six / name) == pins[name], name
for name, key in zip(files, ['worker','host','frozen_library']):
    assert pins[name] == build[key]
archive = sources / 'rebuild-inputs.tar.gz'
assert digest(archive) == read(Path(__file__).with_name('kernel-identities.json'))['support_sha256']
with tarfile.open(archive) as bundle:
    def source(name):
        k = retained['chunk_code'] + '/' + name
        data = bundle.extractfile(k).read()
        assert sha256(data).hexdigest() == summary['sources'][k]
        return data.decode()
    wrapper, host, linker = map(source, ('fixture-wrap.c','probe-host.rs','build.py'))
    assert 'if (input_size <= ((size_t)1 << 20))' in wrapper
    assert 'encode_selected = encode_parallel;' in wrapper
    assert 'libfrozen_fixture.dylib' in wrapper and 'resolve(library, "fixture_encode")' in wrapper
    assert 'const LARGE_ROUTE_BOUNDARY: usize = 1 << 20;' in host
    assert '.unwrap_or(3).clamp(1, 4)' in host
    assert 'scope.spawn(move || produce(' in host
    assert 'pack_into("<I", data, start + site, branches[site])' in linker
    source('primary.S')
    offsets = {k:int(re.search(r'^'+k+r' = (\d+)$', linker, re.M)[1])
               for k in ['ENTRY','SITE','LAZY','REFILL_SITE']}
    assert set(offsets.values())==set(map(int,build['branches']))
def text_section(b):
    assert struct.unpack_from('<I',b)[0]==0xfeedfacf
    off=32
    for _ in range(struct.unpack_from('<I',b,16)[0]):
        cmd,size=struct.unpack_from('<II',b,off)
        if cmd==0x19:
            for i in range(struct.unpack_from('<I',b,off+64)[0]):
                at=off+72+80*i
                if b[at:at+16].rstrip(b'\0')==b'__text' and b[at+16:at+32].rstrip(b'\0')==b'__TEXT':
                    base,n,offset=struct.unpack_from('<QQI',b,at+32)
                    return base,b[offset:offset+n]
        off+=size
    raise ValueError('Missing text section')
def sym(path):
    symbols={}
    for line in subprocess.check_output(['nm','-n',path]).decode().splitlines():
        if len(line.split())==3:
            address,kind,name=line.split()
            if kind in ('T','t'):symbols[name]=int(address,16)
    return symbols
# Verify the retained serial variant directly against the linked fixture library.
recipe = sources.parent / 'retained-match-search/native-inputs.tar.gz'
git = ['git','-C',str(level6)]
root = Path(subprocess.check_output([*git, 'rev-parse', '--show-toplevel']).decode().strip())
rel = recipe.resolve().relative_to(root)
blob = subprocess.check_output(['git','-C',root,'show','d57e20ce7fed508c0d5be8f3c599bcb0d54d0bf7:'+str(rel)])
assert sha256(blob).hexdigest()=='65202f4a5cd7d1ce63140df615d3bb8ece3b94f05a426e1dfc063975592a323b'
with tarfile.open(fileobj=io.BytesIO(blob)) as bundle:
    pinned = bundle.extractfile('build-pins.json').read()
    assert pinned == (six/'serial-parent/build-pins.json').read_bytes()
    serial = json.loads(pinned)
    chosen, = [k for k,v in serial['variants'].items() if v['object']==pins['serial-parent/program.o'] and v['worker']==pins['serial-parent/worker']]
    assert chosen=='inverted-mask'
    member = chosen+'/transform.json'
    raw = bundle.extractfile(member).read()
    assert sha256(raw).hexdigest()==serial['inputs'][member]
    changes = json.loads(raw)
    assert digest(six/'serial-parent/native/region.bin')==changes['candidate_code']
lib = six / 'actors/mech/libfrozen_fixture.dylib'
origin, section = text_section(lib.read_bytes())
symbols = sym(lib)
parser = symbols['_mech_guarded_history_fill_parser']-origin
refill = symbols['_mech_linear_history_refill_kernel']-origin
assert parser >= 0 and refill >= 0
for change in changes['word_changes']:
    assert struct.unpack_from('<I', section, parser+change['offset'])[0]==change['new']
refill_pin = read(Path(__file__).with_name('kernel-identities.json'))['kernels']['refill']
assert sha256(section[refill:refill+refill_pin['bytes']]).hexdigest()==changes['refill_code']==refill_pin['sha256']
serial_checks=dict(variant=chosen,region_sha256=changes['candidate_code'],refill_sha256=changes['refill_code'],
                   parser_bytes=(six/'serial-parent/native/region.bin').stat().st_size,
                   verified_linked_word_offsets=[c['offset'] for c in changes['word_changes']],
                   recipe_sha256=sha256(blob).hexdigest())
cases = {}
boundary = 1 << 20
fixtures = {row['name']:row for row in read(six / 'inputs/fixtures-as-measured.json')}
for f in read(ref / 'level12-fixture-stage/fixtures.json'):
    old = fixtures[f['name']]
    assert all(f[k]==old[k] for k in ('input_bytes','input_sha256','prefix_bytes','capacity'))
    assert Path(f['input']).stat().st_size == f['input_bytes'] and digest(Path(f['input'])) == f['input_sha256']
    assert Path(f['prefix']).read_bytes()==(six/'inputs/fixtures'/Path(old['prefix']).parent.name/'prefix').read_bytes()
    cases[f['name']] = f['input_bytes']
corpus = read(six / 'inputs/silesia-corpus.json')['files']
assert corpus == read(ref / 'silesia/corpus.json')['files']
for name, f in corpus.items():
    p = ref/'silesia'/name
    assert p.stat().st_size == f['bytes'] and digest(p) == f['sha256']
assert len(cases)==81 and len(corpus)==12
assert max(cases.values()) <= boundary < min(x['bytes'] for x in corpus.values())
result = dict(method='Static dispatch from pinned source, retained compile flags and input lengths. Default worker environment.',
              origin={k:pins[k] for k in files}, source_archive_sha256=digest(archive),
              source_files_sha256=summary['sources'], build_args=retained['compile_args'],
              boundary_inclusive=boundary, serial='actors/mech/libfrozen_fixture.dylib',
              serial_checks=serial_checks, serial_fixture_bytes=cases, parallel_silesia_bytes={k:v['bytes'] for k,v in corpus.items()},
              default_producers=3, archived_parser_hook_offsets=offsets,
              historical_schedule={k:build[k] for k in ['stripe_pages','lead_pages','page_bytes','max_head_patches','tokens_per_packet']})
out.write_text(json.dumps(result,indent=2)+'\n')
print('Frozen serial fixtures:', len(cases), 'largest:', max(cases.values()))
print('Parallel Silesia files:', len(corpus), 'smallest:', min(x['bytes'] for x in corpus.values()))
