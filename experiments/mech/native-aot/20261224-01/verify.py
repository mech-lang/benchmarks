"""Validate program identities, process boundaries and the independent stage study."""
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'tools/qualification'))
from import_mech_aot import FULL, check_cohort, require, sha
from mech_aot_build import VERSIONS, source_path


def read(path):
    return json.loads(path.read_text())


def verify():
    revision, _ = VERSIONS[HERE.name]
    build, runs, groups = check_cohort(ROOT, HERE.relative_to(ROOT), FULL, revision=revision, trials=12)
    intervals = list(runs['runs'])
    for name, rows in groups.items():
        src = source_path(HERE.name, name)
        require(sha(src) == build['programs'][name]['source_sha256'], name + ' source')
        print(name, statistics.median(r['elapsed_seconds'] for r in rows))
    previous = HERE.parent / '20261223-08/build.json'
    old = read(previous)
    study = read(HERE / 'stages.json')
    require(study['revision'] == revision and study['start_revision'] == old['compiler_revision']
            and sha(previous) == study['prior_build_sha256']
            and sha(HERE / 'build.json') == study['build_sha256'], 'study revisions')
    require(set(study['stages']) == {'binarytrees', 'pidigits', 'fannkuchredux'}, 'coverage')
    for name, stage in study['stages'].items():
        builds = {'previous': old['programs'][name], 'current': build['programs'][name]}
        if name == 'binarytrees':
            builds['compiler_only'] = study['original_source_build']
            for key in ('environment', 'link'):
                require(builds['compiler_only'][key] == builds['current'][key], 'runtime recipe')
            require(builds['compiler_only']['emit'] == builds['previous']['emit'], 'original source recipe')
        source = builds.get('compiler_only', builds['current'])['source_sha256']
        require(source == builds['previous']['source_sha256'], 'source equivalence')
        rounds = 12 if name == 'binarytrees' else 8
        require(stage['rounds'] == rounds and len(stage['timings']) == rounds * len(builds), 'count')
        require(len(stage['counters']) == 12, 'profile count')
        for mode in ('timings', 'counters'):
            intervals.extend(stage[mode])
            order = list(builds) if mode == 'timings' else ['previous', 'current']
            for i in range(1, (rounds if mode == 'timings' else 6) + 1):
                rows = [r for r in stage[mode] if r['trial'] == i]
                require(sorted(r['build'] for r in rows) == sorted(order), name + ' round')
                if mode == 'timings':
                    require([r['build'] for r in rows] == stage['order'][(i-1) % len(stage['order'])],
                            name + ' order')
                for row in rows:
                    require(row['binary_sha256'] == builds[row['build']]['binary_sha256']
                            and (row['stdout_bytes'], row['stdout_sha256']) == FULL[name][1:]
                            and row['started_utc'] > stage['frozen_utc'] and row['elapsed_seconds'] > 0,
                            name + ' process')
                    if mode == 'counters':
                        require(min(row[k] for k in ('instructions', 'cycles', 'peak_phys_bytes')) > 0,
                                name + ' profile')
            for label in order:
                key = 'elapsed_seconds' if mode == 'timings' else 'instructions'
                print(name, label, key, statistics.median(r[key] for r in stage[mode] if r['build'] == label))
    end = None
    for row in sorted(intervals, key=lambda r: r['started_utc']):
        start = datetime.fromisoformat(row['started_utc'])
        require(end is None or end <= start, 'overlap')
        end = datetime.fromisoformat(row['finished_utc'])
        require(end >= start, 'duration')


if __name__ == '__main__':
    verify()
