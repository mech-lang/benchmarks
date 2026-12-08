"""Measure wider initial packets in the standalone C diagnostic."""

from argparse import ArgumentParser
from difflib import unified_diff
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile, copytree
from subprocess import run


def transform(source, width):
    assert source.count('#define HC_BUCKET_WIDTH 4\ntypedef u64 hc_bucket_t;') == 1
    source=source.replace('#define HC_BUCKET_WIDTH 4\ntypedef u64 hc_bucket_t;',
                          '#define HC_BUCKET_WIDTH 8\ntypedef __uint128_t hc_bucket_t;')
    if width == 8:
        return source
    old='\tstruct hc_bucket_slots next_tab[MATCHFINDER_WINDOW_SIZE];'
    assert source.count(old)==1
    source=source.replace(old,'\tstruct hc_link_slots next_tab[MATCHFINDER_WINDOW_SIZE];')
    anchor='#define HC_MATCHFINDER_TOTAL_HASH_SIZE'
    assert source.count(anchor)==1
    integer='u64'
    helpers=f"""#define HC_REFILL_WIDTH {width}

struct hc_link_slots {{
	mf_pos_t lanes[HC_REFILL_WIDTH];
}};

static forceinline hc_bucket_t
hc_link_read(const struct hc_link_slots *slots)
{{
	{integer} pack;
	memcpy(&pack, slots, sizeof(pack));
	return pack;
}}

static forceinline void
hc_link_write(struct hc_link_slots *slots, hc_bucket_t pack)
{{
	const {integer} compact = ({integer})pack;
	memcpy(slots, &compact, sizeof(compact));
}}

"""
    source=source.replace(anchor,helpers+anchor)
    assert source.count('hc_bucket_read(&mf->next_tab[')==2
    assert source.count('hc_bucket_write(&mf->next_tab[')==2
    source=source.replace('hc_bucket_read(&mf->next_tab[','hc_link_read(&mf->next_tab[')
    source=source.replace('hc_bucket_write(&mf->next_tab[','hc_link_write(&mf->next_tab[')
    # The first four visits come from the original head. Subsequent
    # packets replenish only the compact number of predecessors.
    lines=source.splitlines(keepends=True)
    replacements=0
    for i,line in enumerate(lines[:-1]):
        if 'bucket = hc_link_read(&mf->next_tab[' not in line:
            continue
        assert 'lanes_left = HC_BUCKET_WIDTH;' in lines[i+1]
        lines[i+1]=lines[i+1].replace('HC_BUCKET_WIDTH','HC_REFILL_WIDTH')
        replacements+=1
    assert replacements==2
    return ''.join(lines)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('variant',choices=('head-eight','full-eight'))
    args=cli.parse_args()
    stage=Path(__file__).resolve().parent
    root=stage.parent
    lab=root.parent
    reference=root/'reference-four-exact'
    support=lab.parent/'level6-evidence/libdeflate-reference'
    suite=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator=suite/'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    out=stage/args.variant
    out.mkdir()
    copytree(reference/'lib',out/'lib')
    for name in ('common_defs.h','libdeflate.h','deploy.h'):
        copyfile(reference/name,out/name)
    header=out/'lib/hc_matchfinder.h'
    baseline=header.read_text()
    changed=transform(baseline,4 if args.variant=='head-eight' else 8)
    header.write_text(changed)
    patch=''.join(unified_diff(baseline.splitlines(keepends=True),changed.splitlines(keepends=True),
                               fromfile='a/lib/hc_matchfinder.h',tofile='b/lib/hc_matchfinder.h'))
    (out/'matchfinder.patch').write_text(patch)
    cc=['/usr/bin/clang','-arch','arm64','-O2','-std=gnu11','-DNDEBUG','-mmacosx-version-min=15.0','-I',out]
    compiler=[*cc,'-c',out/'lib/deflate_compress.c','-o',out/'encoder.o']
    linker=[*cc,'-Wl,-dead_strip',lab/'fixture-host.o',out/'encoder.o',reference/'driver.o',
            support/'libdeflate-alloc.o',support/'libdeflate-arm.o',allocator,'-o',out/'worker']
    for cmd in (compiler,linker):
        run(cmd,check=True)
    pins={name:digest(path) for name,path in (
        ('worker',out/'worker'),('program',out/'encoder.o'),
        ('base_header',reference/'lib/hc_matchfinder.h'),('header',header),
        ('control',reference/'worker'),('libdeflate',lab/'libdeflate'),
    )}
    (out/'build-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
    (out/'commands.json').write_text(json.dumps([list(map(str,cmd)) for cmd in (compiler,linker)],indent=2)+'\n')
    print(out/'worker',flush=True)


if __name__=='__main__':
    main()
