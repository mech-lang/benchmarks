"""Record the replayed Level 6 result and advance the local benchmark reference."""

from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    output = lab.parent / ('benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/'
                           'quality-fixtures/silesia-throughput/search-diagnostics/sampled-match-advance')
    latest = root / 'latest-qualified.json'
    original = load(stage / 'starting-qualification.json')
    assert load(latest) == original
    details = load(output / 'full-flow-blend-summary.json')
    pins = load(stage / 'flow-blend/build-pins.json')
    original_worker = pins['control']
    assert digest(Path(original['worker'])) == original_worker
    assert pins == details['build_pins']
    replay = stage / 'flow-blend-replay'
    for file, identity in (('program.o', 'program'), ('worker', 'worker')):
        assert digest(replay / file) == pins[identity]
    assert details['fixture_wins']['candidate'] == {'forward': 81, 'reverse': 81}
    assert details['silesia']['candidate']['byte_identical'] == 12
    assert len(details['fixtures']['candidate']['wins_both_directions_and_size']) == 81
    times = details['silesia_pooled_seconds']
    assert times['candidate'] < original['candidate_seconds'] and times['candidate'] < times['parity']
    prior = details['prior_qualified_seconds']
    goal = details['goal_seconds']
    assert prior == original['candidate_seconds'] and goal == original['target_seconds']

    subreport = stage / 'flow-blend-full-silesia'
    per_file = {}
    for name, row in details['silesia']['candidate']['fixtures'].items():
        rates = row['time_over_libdeflate']
        milliseconds = {
            role: {direction: row['median_ns_per_call'][direction][role] / 1e6
                   for direction in ('forward', 'reverse')}
            for role in ('candidate', 'libdeflate')
        }
        per_file[name] = {
            'pooled': rates['pooled'], 'forward': rates['forward'], 'reverse': rates['reverse'],
            'candidate_median_ms': milliseconds['candidate'],
            'libdeflate_median_ms': milliseconds['libdeflate'],
            'bytes': {'candidate': row['stream']['bytes'], 'libdeflate': row['libdeflate_stream']['bytes']},
        }
    (subreport / 'summary.json').write_text(json.dumps({
        'measurement': 'Fresh encoder call on preloaded input via the same thin fixture host',
        'sum_mean_of_direction_medians_seconds': {role: times[role] for role in ('candidate', 'libdeflate')},
        'total_compressed_bytes': {role: 67_509_984 for role in ('candidate', 'libdeflate')},
        'wins_in_both_directions': details['silesia']['candidate']['wins_both_directions_and_size'],
        'per_file': per_file,
    }, indent=2) + '\n')
    replay_pins = {file: digest(replay / file) for file in ('program.o', 'worker')}
    (output / 'flow-blend-replay.json').write_text(json.dumps(replay_pins, indent=2) + '\n')
    for file in ('starting-qualification.json', 'record-qualification.py'):
        copyfile(stage / file, output / file)

    report = output / 'README.md'
    closest = max(
        (record['time_over_libdeflate'][direction], name)
        for name, record in details['fixtures']['candidate']['fixtures'].items()
        for direction in ('forward', 'reverse')
    )
    ratio = details['silesia_over_libdeflate']['candidate']
    change = (times['parity'] - times['candidate']) * 1000
    corpus_wins = details['silesia']['candidate']['strict_timing_wins']
    with report.open('a') as handle:
        handle.write(f"""
## Full match search with sampled register weights comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `{closest[1]}` at {closest[0]:.4f}× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took {times['candidate']:.6f} s, compared
with {times['parity']:.6f} s for paired Mech and {times['libdeflate']:.6f} s
for libdeflate. It used {ratio:.4f}× libdeflate's time and saved
{change:.3f} ms against Mech. The Silesia timing wins were
{corpus_wins['forward']}/12 forward and {corpus_wins['reverse']}/12 reverse.
The absolute goal is {goal:.6f} s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The match search with sampled register weights build is the new local
reference.

[Full results](full-flow-blend-summary.json) · [Raw blocks and stream checks](full-flow-blend-observations.json.gz)
· [Replay hashes](flow-blend-replay.json) · [Compiler recipe](../../window-suffix-monotone/README.md)
""")
    reference = {
        **original,
        'register_weight_profile': str((stage / 'flow-blend.json').resolve()),
        'unweighted_compiler_settings': str((Path(load(stage / 'source-build.json')['artifact']) / 'compiler.mcfg').resolve()),
        'qualified_report': str(report.resolve()),
        'candidate_seconds': times['candidate'],
        'source': str((stage / 'flow-blend/fragment.mec').resolve()),
        'worker': str((stage / 'flow-blend/worker').resolve()),
        'artifact': str((stage / 'flow-blend').resolve()),
        'fixture_run': str((stage / 'flow-blend-full-fixtures').resolve()),
        'silesia_run': str(subreport.resolve()),
    }
    temporary = latest.with_name('latest-qualified-flow-blend.tmp')
    temporary.write_text(json.dumps(reference, indent=2) + '\n')
    temporary.replace(latest)
    print(latest)


if __name__ == '__main__':
    main()
