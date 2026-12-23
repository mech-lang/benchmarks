"""Rebase fixed time denominators after a chart admission, without changing timings.

The caller supplies the fully populated groups and summaries on the old axes,
and binds the returned receipt to the pre-admission catalog and timing evidence.
Only the canonical time coordinates are in scope. In particular, archived
formatted comparisons and matched-control ratios keep their original meaning.
"""
import json
import math
import statistics

SCHEMA = 'benchmark-time-normalization.v1'
POOLS = ('programs', 'program_inventory')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def positive(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def index(rows, field):
    result = {}
    for row in rows:
        key = row.get(field)
        require(isinstance(key, str) and key and key not in result, f'Missing or duplicate {field}: {key}')
        result[key] = row
    return result


def candidates(data, bench):
    """Only selected eligible timings establish minima. Inventory is rescaled separately."""
    choices = {}
    for language, group in index(bench['groups'], 'language').items():
        keys = group['programs']
        require(isinstance(keys, list) and len(keys) == len(set(keys)), 'Duplicate program in group')
        timed = {}
        for key in keys:
            row = data['programs'].get(key)
            require(row and row['benchmark'] == bench['key'] and row['language'] == language,
                    f'Missing or misgrouped program: {key}')
            if row.get('eligible_for_chart') is False or row.get('seconds') is None:
                continue
            require(positive(row['seconds']), f'Invalid measured time: {key}')
            timed[key] = row['seconds']
        if timed:
            require(group.get('fast') in timed and timed[group['fast']] == min(timed.values()),
                    f'Invalid fastest endpoint: {bench["key"]}/{language}')
        choices.update(timed)
    require(choices, f'No eligible measured programs: {bench["key"]}')
    return choices


def endpoints(data, ref, kind):
    """Use saved choices and coverage, including a deliberately partial summary."""
    selected = ref.get('measured_benchmarks')
    require(selected is None or (type(selected) is list and len(set(selected)) == len(selected)),
            'Malformed aggregate coverage')
    keys = []
    for bench in data['benchmarks']:
        if selected is not None and bench['key'] not in selected:
            continue
        for group in bench['groups']:
            if group['language'] != ref['lang']:
                continue
            key = group.get(kind)
            row = data['programs'].get(key)
            require(key in group['programs'] and row and row.get('eligible_for_chart') is not False
                    and positive(row.get('seconds')), f'Invalid {kind} summary endpoint: {key}')
            keys.append(key)
    require(keys and (selected is None or len(keys) == len(selected)),
            f'Missing summary workload: {ref["lang"]}')
    return keys


def plan(data):
    """Derive a complete receipt before writing any coordinates."""
    benchmarks = index(data['benchmarks'], 'key')
    changes = {}
    for name, bench in benchmarks.items():
        times = candidates(data, bench)
        before, after = bench['baseline_seconds'], min(times.values())
        # An additive admission retains the old winning measurement.
        require(positive(before) and before in times.values(), f'Unrepresented prior time minimum: {name}')
        if before != after:
            changes[name] = dict(benchmark=name, before=before, after=after,
                                 winners=sorted(key for key, t in times.items() if t == after),
                                 changed_program_coordinates=[])

    for pool in POOLS:
        for key, row in sorted(data.get(pool, {}).items()):
            name, seconds = row['benchmark'], row.get('seconds')
            require(name in benchmarks and row.get('key', key) == key, f'Invalid program identity: {key}')
            publication = row.get('publication_record', {})
            require(isinstance(publication, dict) and publication.get('seconds', seconds) == seconds,
                    f'Publication time differs: {key}')
            if seconds is None or (row.get('eligible_for_chart') is False and row.get('y') is None):
                require(row.get('y') is None and publication.get('y') is None, f'Untimed coordinate: {key}')
                continue
            require(positive(seconds) and positive(row.get('y'))
                    and row['y'] == seconds / benchmarks[name]['baseline_seconds'],
                    f'Incorrect program time coordinate: {pool}/{key}')
            published = 'y' in publication
            if published:
                require(positive(publication['y']) and publication['y'] == row['y'],
                        f'Incorrect published time coordinate: {pool}/{key}')
            if name in changes:
                change = changes[name]
                after = seconds / change['after']
                require(positive(after), f'Invalid derived time coordinate: {key}')
                change['changed_program_coordinates'].append(dict(
                    pool=pool, key=key, before=row['y'], after=after, published=published))

    aggregates = []
    for language, ref in index(data['reference_summary'], 'lang').items():
        for kind in ('fast', 'small'):
            keys = endpoints(data, ref, kind)
            rows = [data['programs'][key] for key in keys]
            before = ref[kind]['y']
            expected = statistics.geometric_mean(row['y'] for row in rows)
            require(positive(before) and math.isclose(before, expected, rel_tol=1e-12),
                    f'Incorrect summary time coordinate: {language}/{kind}')
            if any(row['benchmark'] in changes for row in rows):
                after = statistics.geometric_mean(
                    row['seconds'] / changes[row['benchmark']]['after']
                    if row['benchmark'] in changes else row['y'] for row in rows)
                aggregates.append(dict(language=language, kind=kind, programs=keys,
                                       before=before, after=after))
    return dict(schema=SCHEMA, normalizations=list(changes.values()),
                changed_aggregate_coordinates=aggregates)


def project(data, audit, target):
    """Copy only coordinate-bearing paths. Raw source and sample arrays are never edited."""
    benchmarks = {b['key']: dict(b) for b in data['benchmarks']}
    refs = {r['lang']: dict(r) for r in data['reference_summary']}
    view = dict(data, benchmarks=list(benchmarks.values()), reference_summary=list(refs.values()))
    for pool in POOLS:
        if pool in data:
            view[pool] = dict(data[pool])
    for item in audit['normalizations']:
        benchmarks[item['benchmark']]['baseline_seconds'] = item[target]
        for event in item['changed_program_coordinates']:
            key, pool, y = event['key'], event['pool'], event[target]
            require(pool in POOLS, 'Unknown coordinate pool')
            row = dict(view[pool][key], y=y)
            if event['published']:
                row['publication_record'] = dict(row['publication_record'], y=y)
            view[pool][key] = row
    for event in audit['changed_aggregate_coordinates']:
        ref, kind = refs[event['language']], event['kind']
        require(kind in ('fast', 'small'), 'Unknown summary coordinate')
        ref[kind] = dict(ref[kind], y=event[target])
    return view


def apply(data):
    """Apply all lower time minima together and return a JSON-serializable receipt."""
    audit = plan(data)
    if audit['normalizations']:
        data.update(project(data, audit, 'after'))
    return audit


def historical_view(data, audit):
    """Check current axes, reverse the receipt and independently replay its entire delta."""
    try:
        require(not plan(data)['normalizations'], 'Current time baseline is not the minimum')
        previous = project(data, audit, 'before')
        expected = plan(previous)
        require(json.dumps(audit, sort_keys=True, allow_nan=False) ==
                json.dumps(expected, sort_keys=True, allow_nan=False), 'Incomplete or altered time rebase')
        for event in expected['changed_aggregate_coordinates']:
            ref = next(r for r in data['reference_summary'] if r['lang'] == event['language'])
            require(ref[event['kind']]['y'] == event['after'], 'Current aggregate differs from rebase')
        return previous if expected['normalizations'] else data
    except (KeyError, TypeError, AttributeError, OverflowError) as error:
        raise ValueError('Malformed time normalization receipt or catalog') from error
