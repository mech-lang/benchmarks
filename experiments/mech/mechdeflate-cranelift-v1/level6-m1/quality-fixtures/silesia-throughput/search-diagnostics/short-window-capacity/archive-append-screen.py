"""Retain the balanced append screens and their exact input and build identities."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
from shutil import copyfile
from statistics import geometric_mean
import tarfile

from archive import digest, load, write


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('variant', choices=('capacity', 'modulo-shifts'))
    args = cli.parse_args()
    variant = args.variant
    stage = Path(__file__).resolve().parent
    root = stage.parent
    hot = root / 'hot-output-appends'
    qualified = Path(load(stage / 'starting-qualification.json')['qualified_report']).parent
    report = qualified.parent / f'short-window-{variant}'
    report.mkdir(exist_ok=True)
    mode = f'windows-and-{variant}'
    writer = f'hot-{variant}'
    directory = stage / mode
    timing = stage / f'{mode}-timing'
    records = {label: load(timing / f'{label}.json') for label in ('forward', 'reverse')}
    exact = load(stage / f'verified-{mode}.json')
    sample_pins = load(timing / 'pins.json')
    fixtures = exact['fixtures']
    corpus = exact['silesia']
    assert len(fixtures) == 81 and len(corpus) == 12
    assert all(row[mode] == row['incumbent'] for row in fixtures.values())
    assert all(row['streams'][mode] == row['streams']['libdeflate'] for row in corpus.values())
    same = sum(row[mode] == row['libdeflate'] for row in fixtures.values())
    smaller = sum(row[mode]['bytes'] < row['libdeflate']['bytes'] for row in fixtures.values())
    total = sum(row['streams'][mode]['bytes'] for row in corpus.values())
    assert (same, smaller, total) == (74, 7, 67_509_984)
    assert exact['worker_sha256'][mode] == sample_pins['actor_sha256']['candidate'] == digest(directory/'worker')
    assert exact['worker_sha256']['libdeflate'] == sample_pins['actor_sha256']['libdeflate']
    paired = (Path(load(stage / 'starting-qualification.json')['worker']) if variant == 'capacity'
              else stage / 'windows-and-appends' / 'worker')
    assert digest(paired) == sample_pins['actor_sha256']['parity']
    assert exact['corpus_sha256'] == sample_pins['corpus_sha256']
    control_name = 'qualified word stores' if variant == 'capacity' else 'short bounds and direct appends'
    timings = {}
    focused = {'reymont', 'webster', 'dickens', 'xml'}
    for label, rows in records.items():
        assert set(rows) == focused and all(len(row['blocks']) == 6 for row in rows.values())
        timings[label] = {
            name: {'median_ns': row['median_ns_per_call'],
                   'ratio_to_libdeflate': geometric_mean(
                       block['ns']['candidate']/block['ns']['libdeflate'] for block in row['blocks']),
                   'ratio_to_paired_mech': geometric_mean(
                       block['ns']['candidate']/block['ns']['parity'] for block in row['blocks'])}
            for name, row in rows.items()
        }
    bundle_files = {
        'writer.clif': hot / f'{writer}.clif',
        'writer-transform.json': hot / f'{writer}-transform.json',
        'profile/expected-vcode.txt': hot / f'{writer}-profile/expected-vcode.txt',
        'profile/order.txt': hot / f'{writer}-profile/order.txt',
        'writer-compiler-order.json': hot / f'{writer}-placement.json',
        'word-buffer-reuse.py': hot / 'word-buffer-reuse.py',
        'word-append-checks.json': hot / f'{writer}-append-witness/result.json',
        'link-only.sh': hot / 'link-only.sh',
        'link-check.json': directory / 'link-check.json',
        'writer-object-layout.json': hot / writer / 'object-report.json',
        'object-layout.json': directory / 'object-report.json',
        'verify.py': stage / 'verify.py',
        'screen.py': root / 'screen.py',
    }
    if variant == 'capacity':
        bundle_files.update({
            'emit.sh': hot / 'emit.sh',
            'combined-build.sh': stage / 'link-capacity-and-screen.sh',
            'writer-witness-map.json': hot / 'hot-capacity-witness-map.json',
            'search-checks.log': hot / 'hot-capacity-witness.log',
        })
    else:
        bundle_files.update({
            'combined-build.sh': stage / 'link-shifts-and-screen.sh',
            'fold-append-shift-masks.py': stage / 'fold-append-shift-masks.py',
            'direct-append-transform.json': hot / 'hot-direct-transform.json',
        })
    identities = {
        'screen': sample_pins,
        'writer': {key: digest(path) for key, path in {
            'object': hot / writer / 'program.o',
            'worker': hot / writer / 'worker',
            'code': hot / f'{writer}-native/region.bin',
            'relocations': hot / f'{writer}-native/region.relocs',
            'tool': root / 'parser-spill-attribution/replay/target/release/mech-profiled-block-replay',
        }.items()},
        'object': digest(directory / 'program.o'),
        'short_phase': digest(stage / 'short-windows-native/region.bin'),
        'build_inputs': {name: digest(path) for name, path in bundle_files.items()},
    }
    summary = {
        'variant': mode,
        'paired_mech': control_name,
        'timing_scope': 'four Silesia files in both directions, one cycle of six actor orders',
        'timings': timings,
        'exact_streams': {'identical_fixtures': same, 'smaller_fixtures': smaller, 'silesia_bytes': total},
        'build': identities,
    }
    write(report / 'summary.json', summary)
    with gzip.open(report / 'observations.json.gz', 'wt', compresslevel=1) as stream:
        json.dump({'timing': records, 'streams': exact, 'timed_streams': load(timing/'verified.json')}, stream)
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as stream:
        for name, path in bundle_files.items():
            stream.add(path, name)
    for name in ('archive-append-screen.py', 'archive.py'):
        copyfile(stage / name, report / name)
    print(report)


if __name__ == '__main__':
    main()
