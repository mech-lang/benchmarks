"""Audit the measured binaries and the production compiler without executing either benchmark."""
import hashlib,json,re,struct,subprocess,sys,tarfile
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
def read(p):return json.loads(p.read_bytes())
def text(p):
    data=p.read_bytes()
    assert struct.unpack_from('<I',data)[0]==0xfeedfacf
    command=32
    for _ in range(struct.unpack_from('<I',data,16)[0]):
        cmd,size=struct.unpack_from('<II',data,command)
        if cmd==0x19:
            for i in range(struct.unpack_from('<I',data,command+64)[0]):
                o=command+72+80*i
                if data[o:o+16].rstrip(b'\0')==b'__text' and data[o+16:o+32].rstrip(b'\0')==b'__TEXT':
                    addr,n,at=struct.unpack_from('<QQI',data,o+32)
                    return addr,data[at:at+n]
        command+=size
    raise ValueError('no text section')
def routines(p):
    addr,code=text(p)
    results={}
    syms=[]
    for row in subprocess.check_output(['nm','-n',p],stderr=subprocess.DEVNULL).decode().splitlines():
        m=re.fullmatch(r'([0-9a-fA-F]+) [Tt] (.+)',row)
        if m:syms.append((int(m.group(1),16)-addr,m.group(2)))
    for (i,n),(end,_) in zip(syms,syms[1:]+[(len(code),'')]):
        assert 0<=i<=end<=len(code)
        if n.startswith('_mech_compact_numeric_'):
            results[n]={'text_extent_bytes':end-i,'text_extent_sha256':sha(code[i:end])}
    return results
def compare(before,after):
    a,b=routines(before),routines(after)
    same=[k for k in a if a[k]==b.get(k)]
    return {'historic_object':digest(before),'checked_object':digest(after),'historic_numeric_symbols':len(a),'checked_numeric_symbols':len(b),'identical_unrelocated_ranges':len(same),'identical_symbols':same,'changed_symbols':[k for k in a if k in b and a[k]!=b[k]],'only_historic':sorted(a.keys()-b.keys()),'only_checked':sorted(b.keys()-a.keys()),'historic':a,'checked':b}
lib,stage,ref,final6,froot,out=map(Path,sys.argv[1:])
pins=read(final6/'pins.json')
six=ref/'level6/inputs'
for name in ('actors/mech/worker','serial-parent/worker','serial-parent/program.o'):
    assert digest(six/name)==pins['file_sha256'][name]
twelve=read(froot/'receipt.json')
assert digest(froot/'frontend/program.o')==twelve['artifacts']['program.o']
assert digest(froot/'silesia-encoder')==twelve['silesia_actor_sha256']
assert digest(lib/'mechdeflate.mec')==twelve['source_sha256']
cfg=(lib/'compiler.mcfg').read_text()
settings=dict(re.findall(r'name: "([^"]+)" value: "([^"]*)"',cfg))
delta=twelve['configuration']['settings_delta']
for k,v in delta.items():
    if k=='MECH_COMPACT_FUNCTION_ALIGNMENT_LOG2':assert 'function_alignment: '+str(1<<int(v)) in cfg
    elif k in ('MECH_COMPACT_PHASE_BLOCK_LAYOUT','MECH_COMPACT_PHASE_REGISTER_WEIGHTS','MECH_COMPACT_ROOT_TAIL_PROFILE'):
        for f in v.split(';'):
            assert Path(f.split('@')[-1]).name in cfg
    else:assert settings.get(k)==v
for path,h in twelve['configuration']['profiles_sha256'].items():
    assert digest(lib/'profiles'/Path(path).name)==h
archive=final6.parent/'quality-fixtures/silesia-throughput/search-diagnostics/token-packets/rebuild-inputs.tar.gz'
with tarfile.open(archive) as t:
    files={k:t.extractfile('silesia-throughput/probe-encoder-token-packets/'+k).read() for k in ['probe-host.rs','primary.S','build.py']}
    host=files['probe-host.rs'].decode()
    assert 'unwrap_or(3).clamp(1, 4)' in host and 'scope.spawn(move || produce(' in host
    assert 'const LARGE_ROUTE_BOUNDARY: usize = 1 << 20;' in host
    assert 'const TOKENS_PER_PACKET: usize = 8;' in host
    assert 'pack_into("<I", data, start + site, branches[site])' in files['build.py'].decode()
data={'measurement':'Static comparison only. Ranges run to the next text symbol and include alignment padding. Equality is before relocation. Neither matching nor differing extents measure runtime or prove execution.','level6':{'producer_support_sha256':{k:sha(v) for k,v in files.items()},'support_archive_sha256':digest(archive),'measured_worker':pins['file_sha256']['actors/mech/worker'],'serial_worker':pins['file_sha256']['serial-parent/worker'],'default_producers':3,'route_above_bytes':1<<20,'max_tokens_per_packet':8,'comparison':compare(six/'serial-parent/program.o',stage/'level6/diagnostic.o')},'level12':{'historical_silesia_worker':twelve['silesia_actor_sha256'],'source':twelve['source_sha256'],'verified_profile_digests':twelve['configuration']['profiles_sha256'],'verified_settings_delta':delta,'comparison':compare(froot/'frontend/program.o',stage/'level12/diagnostic.o')}}
for k in ('level6','level12'):
    c=data[k]['comparison']
    print(k,c['historic_numeric_symbols'],c['checked_numeric_symbols'],c['identical_unrelocated_ranges'],len(c['changed_symbols']),c['changed_symbols'][:8])
out.write_text(json.dumps(data,indent=2)+'\n')
