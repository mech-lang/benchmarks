"""Export the native program history and refresh the AOT reference table on Mech Pages."""
import argparse
import collections
import copy
import hashlib
import json
from pathlib import Path
import statistics
from urllib.parse import quote

from qualification.import_mech_aot import BASE, REPO, ROOT, SOURCE_REVISION, load
from qualification.blood_evidence import PACKET, SERIES


def receipt(path):
    return f'{REPO}/blob/{SOURCE_REVISION}/{path}'


def inspector(key):
    return '/benchmarks/#v=1&inspect=1&detail.program=' + quote(key, safe='')


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def export(target):
    data = load(ROOT/'data/benchmarks.json')
    programs = data['programs']
    recipes = load(ROOT/'data/reproducibility.json')['programs']
    choices = load(ROOT/BASE/'admission.json')['choices']
    games = load(target/'game-comparisons.json')
    assert games['hardware']=='Apple M3' and set(choices)=={r['key'] for r in games['cases']}
    older = games.setdefault('previous_cases', copy.deepcopy(games['cases']))
    prior = {c['key']:c for c in older}
    sources = {}
    history = []
    endpoints = {}
    for directory, suffix in [(BASE.parent,'mec'), (PACKET,'blood')]:
        for file in sorted((ROOT/directory).rglob('*.'+suffix)):
            if '.build' not in file.parts:
                sources.setdefault(hashlib.sha256(file.read_bytes()).hexdigest(),file.read_bytes())
    for p in programs.values():
        if p['language'] in ('blood','mech'):
            for digest in p['files']:
                sources[digest] = data['files'][digest]['code'].encode()

    def source(digest, lang):
        raw = sources[digest]
        assert hashlib.sha256(raw).hexdigest()==digest
        name = digest + ('.mec.txt' if lang=='mech' else '.blood.txt')
        file = target/'implementation-sources'/name
        if file.exists():
            assert file.read_bytes()==raw
        else:
            file.write_bytes(raw)
        return '/benchmarks/implementation-sources/'+name

    def endpoint(key):
        program = programs[key]
        digest, = program['files']
        assert program['seconds']==statistics.median(program['samples'])
        return dict(program=key, seconds=program['seconds'], samples=program['samples'],
                    loc=program['loc'], source_sha256=digest, source_url=source(digest,program['language']),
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
        assert latest['seconds']<=earlier['seconds'] and len(latest['samples'])==8
        digest = latest['source_sha256']
        case['mech'] = dict(latest, files=[dict(name=data['files'][digest]['name'],sha256=digest,url=latest['source_url'])],
                            original_url=row['source_url'], report=row['report'], version=recipe['version_label'],
                            host=recipe['host'])
    games['timing'] = 'Whole-process median from launch through exit, including I/O. Mech AOT uses eight observations per workload. The Rust and JIT records retain their original sample counts.'
    games['selection'] = 'Fastest eligible Mech AOT and Rust AOT programs on Apple M3. Mech was measured in December 2026 and Rust in October 2026.'
    for lang,root in [('mech',BASE.parent),('blood',PACKET/'native-v1')]:
        paths = sorted((ROOT/root).glob('20*/runs.json'))
        if lang=='mech':
            paths.extend([ROOT/BASE/variant/'runs.json' for variant in ('compact','short')])
        for path in paths:
            doc = load(path)
            relative = path.relative_to(ROOT)
            assert doc['language']==lang and 'Apple M3' in doc['hardware']
            power = {'Battery Power':'Battery','AC Power':'AC'}[doc['power'].split("'")[1]]
            exec_path = path.with_name('execution-runs.json')
            execution = load(exec_path) if exec_path.exists() else None
            if execution:
                assert all(execution[k]==doc[k] for k in ('revision','power','language','input_pins'))
            by_bench = collections.defaultdict(list)
            for sample in doc['runs']:
                assert sample['valid'] and sample['exit_code']==0 and not sample['timed_out']
                by_bench[sample['benchmark']].append(sample)
            for b,rows in by_bench.items():
                digest, = {r['source_sha256'] for r in rows}
                values = [r['elapsed_seconds'] for r in rows]
                variant = path.parent.name if path.parent.name in ('compact','short') else 'fast'
                entry = dict(language=lang, benchmark=b, variant=variant, revision=doc['revision'],
                             recorded_at=rows[0]['started_utc'], power=power, samples=values,
                             seconds=statistics.median(values), source_sha256=digest, source_url=source(digest,lang),
                             report=receipt(relative), cohort=path.parent.name)
                if execution:
                    probes = [r for r in execution['runs'] if r['benchmark']==b]
                    assert len(probes)==len(rows) and all(r['source_sha256']==digest and r['valid']
                        and r['stdout']==rows[0]['stdout'] and 0<r['execution_seconds']<=r['elapsed_seconds'] for r in probes)
                    probes = [r['execution_seconds'] for r in probes]
                    entry.update(execution_samples=probes, execution_seconds=statistics.median(probes),
                                 execution_report=receipt(exec_path.relative_to(ROOT)))
                if relative==SERIES or BASE in relative.parents:
                    key = next(k for k,p in programs.items() if p['benchmark']==b and p['language']==lang and p['report']==str(relative))
                    assert programs[key]['samples']==values and programs[key]['files']==[digest] and power=='AC'
                    entry.update(program=key, implementation_url=inspector(key))
                history.append(entry)
    for key,p in programs.items():
        if p['language']=='blood' and p['variant']!='fast':
            history.append(dict(endpoint(key), language='blood', benchmark=p['benchmark'], variant=p['variant'],
                                revision=load(ROOT/SERIES)['revision'], power='AC', report=receipt(p['report']), cohort='ranked'))
    assert len({h['program'] for h in history if 'program' in h})==46
    history.sort(key=lambda r:r['recorded_at'], reverse=True)
    save(target/'game-history.json',dict(schema='mech.game-history.v1', hardware=games['hardware'],
         workloads={c['key']:c['title'] for c in games['cases']}, mech_endpoints=endpoints, series=history))
    save(target/'game-comparisons.json',games)
    print(len(history),'history entries,',sum(c['mech']['seconds']<c['rust']['seconds'] for c in games['cases']),'AOT wins')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('benchmarks_dir', type=Path, help='Mech website public/benchmarks directory')
    export(parser.parse_args().benchmarks_dir)
