"""Verify the pinned archived Level 6 actors and stage inputs without timing."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import tarfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('recipe', type=Path)
parser.add_argument('corpus', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--campaign-commit', required=True)
args = parser.parse_args()
recipe = args.recipe.resolve()
release = recipe / 'final-parallel'
quality = recipe / 'quality-fixtures/silesia-throughput/search-diagnostics/token-packets'
measure = recipe / 'fixture-parity/measure.py'
source_corpus = args.corpus.resolve()
output = args.output.resolve()
digest = run_path(str(release / 'replay.py'))['digest']
read = lambda path: json.loads(path.read_text())
pins = read(release / 'pins.json')
bundle = release / 'replay-inputs.tar.gz'
assert digest(bundle) == pins['archive_sha256']
assert digest(release / 'fixture-index.json') == pins['fixture_index_sha256']
assert digest(release / 'compiler-worktree.patch') == pins['worktree_patch_sha256']
assert digest(measure) == read(quality / 'plan.json')['file_sha256']['harness']
output.mkdir()
inputs = output / 'inputs'
inputs.mkdir()
with tarfile.open(bundle) as archive:
    names = archive.getnames()
    assert len(names) == len(set(names)) and set(names) == set(pins['file_sha256'])
    archive.extractall(inputs, filter='data')
for name, checksum in pins['file_sha256'].items():
    assert digest(inputs / name) == checksum, name
actors = {'mech': inputs / 'actors/mech/worker', 'libdeflate': inputs / 'actors/libdeflate'}
fixtures = read(release / 'fixture-index.json')
assert len(fixtures) == len({case['name'] for case in fixtures}) == 81
for case in fixtures:
    for lane in ('input', 'prefix'):
        case[lane] = str(inputs / 'inputs' / case[lane])
corpus_manifest = inputs / 'inputs/silesia-corpus.json'
corpus = output / 'silesia'
corpus.mkdir()
(corpus / 'corpus.json').write_bytes(corpus_manifest.read_bytes())
prefix = corpus / 'empty-prefix'
prefix.write_bytes(b'')
files = read(corpus_manifest)['files']
assert len(files) == 12
silesia = []
for name, row in files.items():
    data = corpus / name
    data.symlink_to(source_corpus / name)
    silesia.append({'name': name, 'input': str(data), 'prefix': str(prefix),
                    'prefix_bytes': 0, 'capacity': 0, 'input_bytes': row['bytes'],
                    'input_sha256': row['sha256']})
verify = run_path(str(measure))['verify']
expected = read(quality / 'verified.json')
observed = {}
for suite, cases in [('fixtures', fixtures), ('silesia', silesia)]:
    observed[suite] = {}
    for case in cases:
        proof = verify(case, actors)
        assert proof == expected[suite][case['name']], (suite, case['name'])
        observed[suite][case['name']] = proof
    print(suite, len(cases), 'archived stream identities and independent raw inflation passed', flush=True)
assert observed == expected
for name, data in [('fixtures.json', fixtures), ('verified.json', observed), ('prepared.json', {
        'campaign_commit': args.campaign_commit,
        'level': 6, 'bundle_sha256': digest(bundle),
        'actor_sha256': {name: digest(path) for name, path in actors.items()},
        'corpus_manifest_sha256': digest(corpus_manifest),
        'historical_oracle_sha256': digest(quality / 'verified.json'),
        'verify_harness_sha256': digest(measure),
        'fixture_count': len(fixtures), 'silesia_count': len(silesia), 'timed_calls': 0,
    })]:
    (output / name).write_text(json.dumps(data, indent=2) + '\n')
