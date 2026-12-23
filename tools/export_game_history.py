"""Export whole-process Mech AOT history and refresh the AOT reference table on Mech Pages."""
import argparse
import collections
import copy
import hashlib
import json
from pathlib import Path
import statistics
from urllib.parse import quote

from qualification.import_mech_aot import BASE, REPO, ROOT, SOURCE_REVISION, load
from qualification.native_policy import check_recipe


def receipt(path):
    return f'{REPO}/blob/{SOURCE_REVISION}/{path}'


def inspector(key):
    return '/benchmarks/#v=1&inspect=1&detail.program=' + quote(key, safe='')


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def run_files():
    # Archive earlier candidates separately from the admitted AC campaign.
    # A newer experiment must not enter this release just by appearing on disk.
    for folder in sorted((ROOT/BASE.parent).glob('20*')):
        if folder.name >= BASE.name:
            continue
        for variant in ('fast','compact','short'):
            path = (folder if variant=='fast' else folder/variant)/'runs.json'
            if path.is_file():
                yield path.relative_to(ROOT), variant, folder.name
    for variant in ('fast','compact','short'):
        yield (BASE if variant=='fast' else BASE/variant)/'runs.json', variant, BASE.name


def export(target):
    data = load(ROOT/'data/benchmarks.json')
    programs = data['programs']
    recipes = load(ROOT/'data/reproducibility.json')['programs']
    admission = load(ROOT/BASE/'admission.json')
    assert admission['source_revision']==SOURCE_REVISION
    choices = admission['choices']
    games = load(target/'game-comparisons.json')
    assert games['hardware']=='Apple M3' and set(choices)=={r['key'] for r in games['cases']}
    older = games.setdefault('previous_cases', copy.deepcopy(games['cases']))
    prior = {c['key']:c for c in older}
    sources = {}
    history = []
    endpoints = {}
    for file in sorted((ROOT/BASE.parent).rglob('*.mec')):
        if '.build' not in file.parts:
            raw = file.read_bytes()
            sources.setdefault(hashlib.sha256(raw).hexdigest(),raw)
    for p in programs.values():
        if p['language']=='mech':
            for digest in p['files']:
                sources[digest] = data['files'][digest]['code'].encode()

    def source(digest):
        raw = sources[digest]
        assert hashlib.sha256(raw).hexdigest()==digest
        name = digest + '.mec.txt'
        file = target/'implementation-sources'/name
        if file.exists():
            assert file.read_bytes()==raw
        else:
            file.write_bytes(raw)
        return '/benchmarks/implementation-sources/'+name

    def endpoint(key):
        program = programs[key]
        assert program['language']=='mech'
        digest, = program['files']
        assert program['seconds']==statistics.median(program['samples'])
        return dict(program=key, seconds=program['seconds'], samples=program['samples'],
                    loc=program['loc'], source_sha256=digest, source_url=source(digest),
                    implementation_url=inspector(key), recorded_at=recipes[key]['recorded_at'])

    for case in games['cases']:
        b = case['key']
        old = prior[b]
        assert old['rust']==case['rust'] and old['mech']['program']==choices[b]['before']['fast']
        endpoints[b] = {stage:{kind:endpoint(key) for kind,key in rows.items()}
                        for stage,rows in choices[b].items()}
        earlier,latest = (endpoints[b][stage]['fast'] for stage in ['before','after'])
        assert earlier['samples']==old['mech']['samples'] and earlier['seconds']==old['mech']['seconds']
        key = latest['program']
        row, recipe = programs[key],recipes[key]
        assert latest['seconds']<=earlier['seconds']
        digest = latest['source_sha256']
        case['mech'] = dict(latest, files=[dict(name=data['files'][digest]['name'],sha256=digest,url=latest['source_url'])],
                            original_url=row['source_url'], report=row['report'], version=recipe['version_label'],
                            host=recipe['host'])
    games['timing'] = 'Whole-process median from launch through exit, including startup, input and output.'
    games['selection'] = 'Fastest eligible Mech AOT and Rust AOT programs on Apple M3. Mech was measured in December 2026 and Rust in October 2026.'
    admitted = {(programs[key]['report'], programs[key]['benchmark']):key for key in admission['programs']}
    for path, variant, cohort in run_files():
        doc, build = load(ROOT/path), load(ROOT/path.with_name('build.json'))
        current = BASE in path.parents
        assert doc['language']=='mech' and 'Apple M3' in doc['hardware']
        assert doc['revision']==build['compiler_revision']
        power = {'Battery Power':'Battery','AC Power':'AC'}[doc['power'].split("'")[1]]
        by_bench = collections.defaultdict(list)
        for sample in doc['runs']:
            assert sample['valid'] and sample['exit_code']==0 and not sample['timed_out']
            binary = build['programs'][sample['benchmark']]
            assert all(sample[k]==binary[k] for k in ('source_sha256','binary_sha256'))
            by_bench[sample['benchmark']].append(sample)
        for b,rows in by_bench.items():
            try:
                check_recipe(b,build['programs'][b])
            except ValueError:
                # The earlier FASTA builds lacked the required floating-point work.
                # A bad build in the current campaign must block publication.
                if current or b!='fasta':
                    raise
                continue
            digest = rows[0]['source_sha256']
            values = [r['elapsed_seconds'] for r in rows]
            entry = dict(language='mech', benchmark=b, variant=variant, revision=doc['revision'],
                         recorded_at=rows[0]['started_utc'], power=power, samples=values,
                         seconds=statistics.median(values), source_sha256=digest, source_url=source(digest),
                         report=receipt(path), cohort=cohort)
            if current:
                key = admitted.pop((str(path),b))
                program = programs[key]
                assert program['language']=='mech' and program['variant']==variant and power=='AC'
                assert program['samples']==values and program['files']==[digest]
                entry.update(program=key, implementation_url=inspector(key))
            history.append(entry)
    assert not admitted, 'Missing Mech AOT measurements'
    history.sort(key=lambda r:r['recorded_at'], reverse=True)
    save(target/'game-history.json',dict(schema='mech.game-history.v1', hardware=games['hardware'],
         workloads={c['key']:c['title'] for c in games['cases']}, mech_endpoints=endpoints, series=history))
    save(target/'game-comparisons.json',games)
    print(len(history),'history entries,',sum(c['mech']['seconds']<c['rust']['seconds'] for c in games['cases']),'AOT wins')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('benchmarks_dir', type=Path, help='Mech website public/benchmarks directory')
    export(parser.parse_args().benchmarks_dir)
