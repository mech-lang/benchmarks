"""Archive the complete late search qualification and its exact rebuild inputs."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile


MODE = 'late-search-flags'


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    initial = load(stage/'starting-qualification.json')
    studies = Path(initial['qualified_report']).parent.parent
    report = studies/MODE
    parent = studies/'both-full-probes'
    report.mkdir(exist_ok=True)
    helpers = run_path(str(root/'guarded-history-fill/archive.py'))
    score = run_path(str(lab/'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    exact = helpers['verify'](stage, MODE, initial, lab)
    fixtures, fixture_times = helpers['timings'](stage/f'{MODE}-full-fixtures', exact, MODE, 'incumbent', 81, 3)
    silesia, times = helpers['timings'](stage/f'{MODE}-full-silesia', exact, MODE, 'parity', 12, 1)
    transform = root/'hot-output-appends/hot-late-search-flags-transform.json'
    proof = load(stage/MODE/'shift-only.json')
    assert proof['updated_words']==30 and proof['unchanged_symbol_addresses']==899
    output_scores = {role:score(fixtures,role) for role in ('candidate','incumbent')}
    corpus_scores = {role:score(silesia,role) for role in ('candidate','parity')}
    file_ms = {name: {
        way:{role:ns/1e6 for role,ns in silesia[way][name]['median_ns_per_call'].items()}
        for way in ('forward','reverse')
    } for name in silesia['verified']}
    files = {
        'fold-emitted-shift-masks.py':stage/'fold-emitted-shift-masks.py',
        'check-shift-only.py':stage/'check-shift-only.py',
        'append-plan.json':root/'hot-output-appends/hot-direct-transform.json',
        'writer-pins.json':parent/'writer-pins.json',
        'expected-transform.json':transform,
        'object-report.json':root/'hot-output-appends/hot-late-search-flags/object-report.json',
        'replace-region.py':root/'parser-spill-attribution/replay/replace-region.py',
        'check-anchor.py':root/'linear-history-refill/check-anchor.py',
        'check-link.py':root/'guarded-history-fill/check-link.py',
    }
    link_inputs = {Path(name).name:sha for name,sha in load(parent/'build-pins.json')['link_inputs'].items()}
    pins = {
        'base':load(parent/'replay-hashes.json'),
        'inputs':{name:digest(source) for name,source in files.items()},
        'link_inputs':{role:link_inputs[name] for role,name in (
            ('host','fixture-host.o'),('runtime','fixture-mech.a'),('allocator','mimalloc-2.1.7.o'))},
        'variants':{MODE:{role:digest(stage/MODE/name) for role,name in
                          (('object','program.o'),('worker','worker'))}}
    }
    save(report/'build-pins.json',pins)
    with tarfile.open(report/'native-inputs.tar.gz','w:gz',compresslevel=1) as bundle:
        bundle.add(report/'build-pins.json','build-pins.json')
        for name,source in files.items():
            bundle.add(source,name)
    for path,dst in ((stage/'replay-search-flags.py','replay.py'),
                     (Path(__file__),Path(__file__).name),
                     (stage/'qualify.sh','qualify.sh')):
        copyfile(path,report/dst)
    screen = {name:load(stage/f'{MODE}-timing'/f'{name}.json')
              for name in ('forward','reverse','verified','pins')}
    assert screen['pins']['actor_sha256']['candidate']==pins['variants'][MODE]['worker']
    with gzip.open(report/'observations.json.gz','wt',compresslevel=1) as stream:
        json.dump({'screen':screen,'streams':exact,'full':{'fixtures':fixtures,'silesia':silesia}},stream)
    improved = (times['pooled']['candidate'] < initial['candidate_seconds']
                and all(times[way]['candidate'] < times[way]['parity'] for way in ('forward','reverse'))
                and len(output_scores['candidate']['wins_both_directions_and_size'])==81)
    full = {'variant':MODE, 'fixture_seconds':fixture_times, 'silesia_seconds':times,
            'fixtures':output_scores, 'silesia':corpus_scores, 'file_ms':file_ms,
            'link_check':proof, 'transform':load(transform)}
    save(report/'summary.json',{'previous_seconds':initial['candidate_seconds'],'target_seconds':initial['target_seconds'],
                                'full':full,'pins':pins,'new_absolute_best':improved})
    print(report)


if __name__ == '__main__':
    main()
