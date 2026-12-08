"""Archive the full short-mask comparison and its exact replay."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile


MODE='short-fixed-mask'


def load(path):
    return json.loads(path.read_text())


def write(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    stage=Path(__file__).resolve().parent
    root=stage.parent
    lab=root.parent
    hot=root/'hot-output-appends'
    prior=load(stage/'source-build.json')
    previous=Path(prior['qualified_report']).parent
    report=previous.parent/MODE
    report.mkdir(exist_ok=True)
    tools=run_path(str(root/'guarded-history-fill/archive.py'))
    score=run_path(str(lab/'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    exact=tools['verify'](stage,MODE,prior,lab)
    fixtures,ftimes=tools['timings'](stage/f'{MODE}-full-fixtures',exact,MODE,'incumbent',81,3)
    silesia,times=tools['timings'](stage/f'{MODE}-full-silesia',exact,MODE,'parity',12,1)
    file_ms={name:{way:{role:ns/1e6 for role,ns in silesia[way][name]['median_ns_per_call'].items()}
                   for way in ('forward','reverse')} for name in silesia['verified']}
    fixture_scores={role:score(fixtures,role) for role in ('candidate','incumbent')}
    corpus_scores={role:score(silesia,role) for role in ('candidate','parity')}
    link=load(stage/MODE/'native-rewrite-check.json')
    assert link['updated_words']==8 and link['unchanged_symbol_addresses']==899
    improve=(times['pooled']['candidate']<prior['candidate_seconds']
             and all(times[d]['candidate']<times[d]['parity'] for d in ('forward','reverse'))
             and len(fixture_scores['candidate']['wins_both_directions_and_size'])==81)
    files={
        'short-match-mask.py':stage/'short-match-mask.py',
        'replace-region.py':root/'parser-spill-attribution/replay/replace-region.py',
        'check-link.py':root/'guarded-history-fill/check-link.py',
        'check-anchor.py':root/'linear-history-refill/check-anchor.py',
        'check-shift-only.py':root/'short-numeric-phase/check-shift-only.py',
        'expected-transform.json':hot/'hot-short-fixed-mask-transform.json',
        'parent-summary.json':previous/'summary.json',
        'object-report.json':hot/'hot-late-search-flags/object-report.json',
    }
    assert all(Path(prior[key]).is_absolute() for key in ('native_replay','native_replay_inputs'))
    pinned=load(previous/'build-pins.json')
    stages={'base':load(previous/'replay-hashes.json'),
            'link_inputs':pinned['link_inputs'],
            'variants':{MODE:{key:digest(stage/MODE/name) for key,name in
                              (('object','program.o'),('worker','worker'))}},
            'inputs':{name:digest(path) for name,path in files.items()}}
    assert stages['base']['worker']==digest(Path(prior['worker']))
    layout=hot/'hot-both-full-probes-native/region.vcode'
    offsets=[line for line in layout.read_text().splitlines()
             if line.startswith(';; REGALLOC_BLOCK ') and 'ir=Some(' in line
             and any(f'ir=Some(block{n})' in line for n in (9766,9770,9805,9809))]
    assert len(offsets)==4
    compact=report/'allocation-layout.txt'
    compact.write_text('\n'.join(offsets)+'\n')
    files['allocation-layout.txt']=compact
    stages['inputs']['allocation-layout.txt']=digest(compact)
    write(report/'build-pins.json',stages)
    with tarfile.open(report/'native-inputs.tar.gz','w:gz',compresslevel=1) as bundle:
        bundle.add(report/'build-pins.json','build-pins.json')
        for item,source in files.items():
            bundle.add(source,item)
    screen={key:load(stage/f'{MODE}-timing'/f'{key}.json') for key in ('forward','reverse','verified','pins')}
    assert screen['pins']['actor_sha256']['candidate']==stages['variants'][MODE]['worker']
    data={'previous_seconds':prior['candidate_seconds'], 'target_seconds':prior['target_seconds'],
          'full':{'variant':MODE,'fixture_seconds':ftimes,'silesia_seconds':times,
                  'fixtures':fixture_scores,'silesia':corpus_scores,'file_ms':file_ms,
                  'link_check':link,'transform':load(files['expected-transform.json'])},
          'new_absolute_best':improve,'pins':stages}
    with gzip.open(report/'observations.json.gz','wt',compresslevel=1) as stream:
        json.dump({'screen':screen,'streams':exact,'full':{'fixtures':fixtures,'silesia':silesia}},stream)
    write(report/'summary.json',data)
    for src,name in ((stage/'replay-short-fixed-mask.py','replay.py'),
                     (Path(__file__),Path(__file__).name),
                     (stage/'qualify.sh','qualify.sh')):
        copyfile(src,report/name)
    print(report)


if __name__=='__main__':
    main()
