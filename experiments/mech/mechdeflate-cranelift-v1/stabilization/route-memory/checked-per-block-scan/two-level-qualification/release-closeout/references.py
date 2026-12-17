"""Relocate the retained F workers without changing either timing protocol."""
import copy
import sys
import tarfile
import zlib
from support import (BASE, DRIVERS, FINAL, HIST, MEASURE, PEER, SILESIA, TOKEN, Path,
                     blob, checked, inventory, module, read, require, retained, same, sha, write)

ARCHIVE = 'ec8701d90f5fffadb69d12750e5453442607ad93b82978a58b7b7f17ef6cabe2'
INPUTS = '0791e55831c3a06f85fa1dcd185854e5fb5a81f276c20a7c3f2e9eda3d6bf8d3'
CORPUS = '43a4bd756c15eb336f7adba9d0b3a3764efbc8d3cd6ab91d505f3827a03aad67'
ORACLE = '84d8c0ecbedee5861b9ae46a77225edacb227de9284853c24f917e0a81d70430'
sys.path.insert(0, str(HIST))


def unpack(prior, dest):
    data = checked(prior / (prior.name + '-records.tar.gz'), ARCHIVE)
    stage = 'direct-m1/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/'
    stage += '3a66a014c853e082ad907ed4db1673c9dadf0c69/' + prior.name + '/'
    names = {stage + x: x for x in ('fixture-stage.json', 'fixture-stage/fixtures.json',
                                    'fixture-stage/pinned-peers/pins.json')}
    names.update({'evidence/route-memory-validation/3a66a014c853e082ad907ed4db1673c9dadf0c69/build/word-mismatch-order/' + x: x for x in
                  ('bound/mech-worker', 'bound/metadata.json', 'silesia-encoder')})
    dest.mkdir()
    with tarfile.open(data) as archive:
        for member in archive:
            if member.name in names:
                require(member.isfile(), 'non-file reference')
                path = dest / names.pop(member.name)
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(archive.extractfile(member).read())
                if path.suffix != '.json':
                    path.chmod(0o755)
    require(not names, f'missing archived references {names}')


def control(prior, dest):
    previous = read(checked(prior / 'inputs.json', INPUTS))
    frozen = previous['actor_bindings']['candidate']
    same(frozen['source_sha256'], '653597f08f889908c48610e90aa65e94a77847fb34500d0cc3a046f83cd3d299', 'F source')
    # The historical binding includes private build paths. Consume only the
    # three published runtime artifacts, each independently pinned in inputs.
    for key in ('recipe', 'rebuild_receipt'):
        checked(HIST / (key + '.json'), frozen[key + '_sha256'])
    receipt = read(HIST / 'rebuild_receipt.json')
    for key in ('source_commit', 'configuration', 'configuration_sha256', 'artifacts', 'source_sha256'):
        same(receipt[key], frozen[key], 'historical control ' + key)
    actor = copy.deepcopy(frozen)
    for key, name in [('81', 'bound/mech-worker'), ('silesia', 'silesia-encoder')]:
        actor[key]['path'] = str(checked(dest / name, frozen[key]['sha256']))
    checked(dest / 'bound/metadata.json', frozen['artifacts']['metadata.json'])
    peer = previous['libdeflate']['silesia']
    peer['path'] = str(checked(SILESIA / 'actors/libdeflate', peer['sha256']))
    for name, digest in previous['timing_helper_hashes'].items():
        checked((SILESIA if name == 'silesia_compare.py' else HIST) / name, digest)
    same(previous['silesia_corpus_sha256'], CORPUS, 'corpus pin')
    return previous, actor


def check_stream(data, original, pin):
    same({'bytes': len(data), 'sha256': blob(data)}, pin, 'stream')
    dec = zlib.decompressobj(-15)
    require(dec.decompress(data) + dec.flush() == original and dec.eof
            and not dec.unused_data and not dec.unconsumed_tail, 'raw inflation')


def level6(stage, corpus):
    for f in (FINAL / 'pins.json', FINAL / 'fixture-index.json', TOKEN / 'plan.json',
              TOKEN / 'verified.json', TOKEN / 'confirm.py', MEASURE):
        retained(f)
    pins = read(FINAL / 'pins.json')
    same(pins['libdeflate_revision'], PEER, 'libdeflate revision')
    checked(MEASURE, read(TOKEN / 'plan.json')['file_sha256']['harness'])
    checked(stage / 'inputs/actors/libdeflate', pins['file_sha256']['actors/libdeflate'])
    index = read(checked(FINAL / 'fixture-index.json', pins['fixture_index_sha256']))
    local = read(stage / 'fixtures.json')
    inventory(local, 'name', 81)
    for row, spec in zip(local, index, strict=True):
        expected = dict(spec)
        for field in ('input', 'prefix'):
            name = 'inputs/' + spec[field]
            path = checked(stage / 'inputs' / name, pins['file_sha256'][name])
            same(path.stat().st_size, spec[field + '_bytes'], name)
            expected[field] = str(path)
        same(row, expected, spec['name'])
    streams = read(TOKEN / 'verified.json')
    silesia = read(checked(stage / 'silesia/corpus.json', CORPUS))['files']
    same(len(silesia), 12, 'Silesia count')
    for name, pin in silesia.items():
        for root in (corpus, stage / 'silesia'):
            same(checked(root / name, pin['sha256']).stat().st_size, pin['bytes'], name)
    cases = {'fixtures': local, 'silesia': [{'name': k, 'input_bytes': v['bytes']} for k,v in silesia.items()]}
    for suite, rows in cases.items():
        same(set(streams[suite]), {r['name'] for r in rows}, suite)
    fixtures = streams['fixtures'].values()
    same(sum(x['mech'] == x['libdeflate'] for x in fixtures), 74, 'identical fixtures')
    same(sum(x['mech']['bytes'] < x['libdeflate']['bytes'] for x in fixtures), 7, 'smaller fixtures')
    require(all(x['mech'] == x['libdeflate'] for x in streams['silesia'].values()), 'Silesia streams')
    return cases, streams


def level12(stage, prior, corpus, dest):
    collector = DRIVERS / 'qualify-level12.py'
    retained(collector)
    code = module(collector)
    previous, actor = control(prior, dest)
    from campaign_stats import balanced_cycles, paired_log
    import compare_rebuilt
    from replay import fixture_campaign_controller
    from verify import crossover_plan, verify_leg_order
    files = read(checked(SILESIA / 'corpus.json', CORPUS))['files']
    checked(corpus / 'corpus.json', CORPUS)
    oracle = read(checked(SILESIA / 'complete.json', ORACLE))['independent_inflation']
    silesia = module(SILESIA / 'silesia_compare.py')
    helpers = dict(previous['timing_helper_hashes'], **{'campaign_stats.py': sha(HIST / 'campaign_stats.py')})
    refs, controller, stream_pin, pins = code['verify_fixtures'](stage, previous, dest)
    same(pins['libdeflate_source']['git_revision'], PEER, 'Level 12 peer')
    same(pins['libdeflate_source']['version'], '1.26', 'Level 12 version')
    source = fixture_campaign_controller(controller.read_text(), 2)
    same(blob(source.encode()), read(dest / 'fixture-stage.json')['files']['campaign-controller.py']['sha256'],
         'controller')
    plan = {f'session-{n}': list(crossover_plan(('previous',), n, False)) for n in range(1,4)}
    same(plan, previous['schedule'], 'crossover')
    def historical(given, raw):
        same(given, dest, 'historical stage')
        same(raw, corpus, 'corpus path')
        # The retained collector resolves its recipe relative to experiments/mech.
        # Its implementation is copied verbatim, so supply the original root.
        recipe = BASE.parent / 'mechdeflate-81-v1/recipe.json'
        retained(recipe)
        compare_rebuilt.PARENT = BASE.parent
        host = compare_rebuilt.campaign_host()
        same(host['qualification_host'], 'M1', 'host')
        same(host['model'], previous['host']['model'], 'M1 model')
        return (previous, host, actor, files, oracle, silesia, helpers, balanced_cycles,
                paired_log, fixture_campaign_controller, crossover_plan, verify_leg_order)
    code['historical'] = historical
    return code, previous, actor, files, oracle, helpers, refs, source, stream_pin, pins


def frozen(paths):
    level6(paths.level6, paths.corpus)
    level12(paths.fixtures, paths.historical, paths.corpus, paths.run / 'F')
    targets = [TOKEN / 'confirm.py', MEASURE, TOKEN / 'verified.json', TOKEN / 'plan.json',
               FINAL / 'pins.json', FINAL / 'fixture-index.json', SILESIA / 'silesia_compare.py',
               SILESIA / 'actors/libdeflate', SILESIA / 'complete.json', SILESIA / 'corpus.json',
               *sorted(DRIVERS.glob('*.*'))]
    return {str(f.relative_to(BASE.parent)): retained(f) for f in targets}


if __name__ == '__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument('prior', type=Path)
    args, rest = parser.parse_known_args()
    def option(key):
        return Path(rest[rest.index('--' + key) + 1])
    code, *_ = level12(option('fixture-stage'), args.prior, option('corpus'), option('prior-campaign'))
    # Reuse the frozen crossover, Silesia path and scorer. Only the fixture
    # worker protocol changes. A missing v2 manifest is a hard failure.
    from batch_v2.build import binding
    from batch_v2.collect import collect_leg
    run = option('binding').parent.parent
    dest = run/'batch-v2'
    package = Path(read(run/'identity.json')['paths']['relocated'])
    build = binding(dest,package)
    def batch_leg(out, stage, direction, smoke, workers, raw_controller, pair, fixture_pins, balanced, log_ratio):
        return collect_leg(out,stage,direction,smoke,pair,dest,build,code,balanced,log_ratio)
    code['fixture_leg'] = batch_leg
    sys.argv = [code['__file__'], *rest]
    code['main']()
