"""Archive the combined short-input and output-writer comparison."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile

FULL_MATCH = 'windows-and-full-match'
CONTIGUOUS = 'full-match-and-contiguous'
BOTH_PROBES = 'both-full-probes'


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def bundle(stage, root, report, prior, mode):
    parser = 'hot-both-full-probes' if mode == BOTH_PROBES else 'hot-full-match'
    hot = root / 'hot-output-appends' / parser
    base = root / 'match-result-branches/word-stores'
    writer_report = Path(prior['qualified_report']).parent.parent / 'vector-match-extension'
    old = load(writer_report / 'build-pins.json')
    previous = load(Path(prior['qualified_report']).with_name('build-pins.json'))
    short = 'short-contiguous' if mode != FULL_MATCH else 'short-windows'
    files = {
        'ir': stage / f'{short}.clif',
        'code': stage / f'{short}-native/region.bin',
        'object': stage / mode / 'program.o',
        'worker': stage / mode / 'worker',
    }
    pins = {
        'control': digest(base / 'worker'),
        'base_writer': {k: digest(hot / path) for k, path in [('object','program.o'), ('worker','worker')]},
        'link_inputs': old['link_inputs'],
        'original_ir': digest(stage / 'mech_compact_numeric_56908_vector.clif'),
        'original_code': digest(stage / 'original-phase.bin'),
        'function_flags': digest(stage / 'function-flags.txt'),
        'driver': digest(stage / 'replay-short'),
        'variants': {mode: {key: digest(path) for key, path in files.items()}},
    }
    assert pins['control'] == previous['variants']['word-stores']['worker']
    assert pins['original_code'] == digest(stage / 'exact-replay/region.bin')
    write(report / 'build-pins.json', pins)
    items = (
        (report / 'build-pins.json', 'build-pins.json'),
        (root / 'parser-spill-attribution/replay/replace-region.py', 'replace-region.py'),
        (root / 'guarded-history-fill/check-link.py', 'check-link.py'),
        (root / 'linear-history-refill/check-anchor.py', 'check-anchor.py'),
    )
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for path, label in items:
            archive.add(path, label)
        for filename in ('capture.py', 'capture-settings.json', 'mech_compact_numeric_56908_vector.clif',
                         'original-phase.bin', 'function-flags.txt', 'short-replay.rs', 'build-replay.py',
                         'prepare-short-windows.py', 'short-windows-transform.json',
                         'patch-short-phase.py', 'check-short-link.py'):
            archive.add(stage / filename, filename)
        if mode != FULL_MATCH:
            for name in ('prove-contiguous-input-reads.py', 'short-contiguous-transform.json'):
                archive.add(stage / name, name)
            archive.add(root / 'word-output-stores/coalesce-output.py', 'coalesce-output.py')
    return pins


def writer_bundle(stage, root, report, mode):
    hot = root / 'hot-output-appends'
    base = report.parent / 'vector-match-extension'
    old = load(base / 'build-pins.json')
    parser = 'hot-both-full-probes' if mode == BOTH_PROBES else 'hot-full-match'
    previous = 'hot-full-match' if mode == BOTH_PROBES else 'hot-direct'
    transform = 'lazy-full-match-first.py' if mode == BOTH_PROBES else 'full-match-first.py'
    profile = hot / f'{parser}-profile'
    native = hot / f'{parser}-native'
    sources = {
        'full-match-first.py': stage / transform,
        'coalesce-output.py': root / 'word-output-stores/coalesce-output.py',
        'word-buffer-reuse.py': hot / 'word-buffer-reuse.py',
        'writer-source.clif': hot / f'{previous}.clif',
        'writer-source-witness.json': hot / f'{previous}-witness-map.json',
        'writer-transform.json': hot / f'{parser}-transform.json',
        'writer-witness.json': hot / f'{parser}-witness-map.json',
        'writer-witness-result.json': hot / f'{parser}-witness/result.json',
        'writer-profile/expected-vcode.txt': profile / 'expected-vcode.txt',
        'writer-profile/order.txt': profile / 'order.txt',
    }
    source_pin = (load(report.parent / 'short-window-full-match/writer-pins.json')['writer']['ir']
                  if mode == BOTH_PROBES else old['variants']['hot-direct']['ir'])
    assert digest(sources['writer-source.clif']) == source_pin
    pins = {
        **{key: old[key] for key in (
            'baseline', 'control', 'tool', 'qualified_layout', 'dispatch', 'kernel', 'link_inputs'
        )},
        'inputs': {name: digest(source) for name, source in sources.items()},
        'writer': {
            'ir': digest(hot / f'{parser}.clif'),
            'code': digest(native / 'region.bin'),
            'relocations': digest(native / 'region.relocs'),
            'object': digest(hot / parser / 'program.o'),
            'worker': digest(hot / parser / 'worker'),
        },
    }
    write(report / 'writer-pins.json', pins)
    reuse = (
        'original-region/region.bin', 'original-region/region.relocs',
        'dispatch.clif', 'kernel.clif', 'qualified-layout.json', 'append-kernel.py',
        'replace-region.py', 'check-dispatch.py', 'check-link.py', 'check-anchor.py',
    )
    with (tarfile.open(report / 'writer-inputs.tar.gz', 'w:gz', compresslevel=1) as archive,
          tarfile.open(base / 'native-inputs.tar.gz') as previous):
        archive.add(report / 'writer-pins.json', 'writer-pins.json')
        for name in reuse:
            info = previous.getmember(name)
            archive.addfile(info, previous.extractfile(info))
        for name, source in sources.items():
            archive.add(source, name)


def file_ms(record):
    return {name: {
        way: {role: ns/1e6 for role, ns in record[way][name]['median_ns_per_call'].items()}
        for way in ('forward', 'reverse')
    } for name in record['verified']}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', nargs='?', choices=(FULL_MATCH, CONTIGUOUS, BOTH_PROBES), default=FULL_MATCH)
    mode = cli.parse_args().mode
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / 'starting-qualification.json')
    labels = {FULL_MATCH: 'short-window-full-match', CONTIGUOUS: 'short-window-contiguous',
              BOTH_PROBES: 'both-full-probes'}
    label = labels[mode]
    report = Path(prior['qualified_report']).parent.parent / label
    report.mkdir(exist_ok=True)
    tools = run_path(str(root / 'guarded-history-fill/archive.py'))
    score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    exact = tools['verify'](stage, mode, prior, lab)
    fixtures, fixture_times = tools['timings'](stage / f'{mode}-full-fixtures', exact, mode, 'incumbent', 81, 3)
    silesia, times = tools['timings'](stage / f'{mode}-full-silesia', exact, mode, 'parity', 12, 1)
    link = load(stage / mode / 'link-check.json')
    assert link['unchanged_symbol_addresses'] == 899 and link['unchanged_bytes'] == 1_188_248
    full = {
        'variant': mode, 'fixture_seconds': fixture_times, 'silesia_seconds': times,
        'fixtures': {role: score(fixtures, role) for role in ('candidate', 'incumbent')},
        'silesia': {role: score(silesia, role) for role in ('candidate', 'parity')},
        'file_ms': file_ms(silesia), 'link_check': link,
        'object_report': load(stage / mode / 'object-report.json'),
        'prepared_bounds': load(stage / 'short-windows-transform.json')['bounds'],
    }
    if mode != FULL_MATCH:
        full['contiguous_read_proof'] = load(stage / 'short-contiguous-transform.json')
    improved = (
        times['pooled']['candidate'] < prior['candidate_seconds']
        and all(times[way]['candidate'] < times[way]['parity'] for way in ('forward', 'reverse'))
        and len(full['fixtures']['candidate']['wins_both_directions_and_size']) == 81
    )
    summary = {
        'previous_seconds': prior['candidate_seconds'], 'target_seconds': prior['target_seconds'],
        'full': full, 'new_absolute_best': improved, 'pins': bundle(stage, root, report, prior, mode),
    }
    if mode != CONTIGUOUS:
        writer_bundle(stage, root, report, mode)
    else:
        writer = load(report.parent / 'short-window-full-match/writer-pins.json')['writer']
        assert all(writer[key] == summary['pins']['base_writer'][key] for key in ('object', 'worker'))
    screened = {
        name: load(stage / f'{mode}-timing' / f'{name}.json')
        for name in ('forward', 'reverse', 'verified', 'pins')
    }
    assert screened['pins']['actor_sha256']['candidate'] == summary['pins']['variants'][mode]['worker']
    scripts = ['archive-full-match.py', 'qualify.sh']
    if mode != CONTIGUOUS:
        linker = 'link-near-win-and-screen.sh' if mode == BOTH_PROBES else 'link-full-match-and-screen.sh'
        scripts.extend(('replay-writer.py', linker))
    for name in scripts:
        copyfile(stage / name, report / name)
    if mode == CONTIGUOUS:
        copyfile(stage / 'link-contiguous-and-screen.sh', report / 'link-contiguous-and-screen.sh')
    copyfile(stage / 'replay-full-match.py', report / 'replay.py')
    write(report / 'summary.json', summary)
    with gzip.open(report / 'observations.json.gz', 'wt', compresslevel=1) as stream:
        json.dump({'streams': exact, 'full': {'fixtures': fixtures, 'silesia': silesia},
                   'screen': screened}, stream)
    print(report)


if __name__ == '__main__':
    main()
