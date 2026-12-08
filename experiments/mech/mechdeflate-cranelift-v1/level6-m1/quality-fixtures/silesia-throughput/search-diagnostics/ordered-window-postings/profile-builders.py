"""Attribute exact encoder time to building page lists in separate diagnostic workers."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import PIPE, Popen, run
import zlib


def counts(stderr):
    lines = [line for line in stderr.splitlines() if line.startswith(b'posting-pages ')]
    assert len(lines) == 1
    pages, preparation_ns, positions = map(int, lines[0].split()[1:])
    return pages, preparation_ns, positions


def observe(worker, path, prefix, input_data, expected):
    check = run([worker, path, prefix, '0', '--verify'], capture_output=True, check=True)
    assert zlib.decompress(check.stdout, -15) == input_data
    assert {'bytes': len(check.stdout), 'sha256': sha256(check.stdout).hexdigest()} == expected
    pages, verification_ns, positions = counts(check.stderr)
    assert pages > 0 and verification_ns > 0 and positions == len(input_data) - 4

    with Popen([worker, path, prefix, '0'], stdin=PIPE, stdout=PIPE, stderr=PIPE) as process:
        try:
            assert process.stdout.readline() == b'READY\n'
            times = []
            for _ in range(2):
                process.stdin.write(b'1\n')
                process.stdin.flush()
                elapsed, compressed = map(int, process.stdout.readline().split())
                assert compressed == expected['bytes']
                times.append(elapsed)
            process.stdin.write(b'0\n')
            process.stdin.flush()
            assert process.wait() == 0
            combined_pages, preparation_ns, combined_positions = counts(process.stderr.read())
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait()
    assert combined_pages == 2 * pages and combined_positions == 2 * positions
    assert 0 < preparation_ns < sum(times)
    return {'pages': pages, 'positions': positions, 'encoder_ns': times,
            'page_preparation_ns_for_both_calls': preparation_ns}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('corpus', type=Path)
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    manifest = (args.corpus / 'corpus.json').read_bytes()
    pin = sha256(manifest).hexdigest()
    verification = json.loads((stage / 'streams-ranges-suffix-ranges.json').read_text())
    assert verification['corpus_sha256'] == pin
    workers = {name: stage / f'{name}-profile/worker' for name in ('ranges', 'gather', 'radix')}
    prefix = stage / 'profile-prefix'
    prefix.write_bytes(b'')
    files = {}
    for name, reference in json.loads(manifest)['files'].items():
        path = args.corpus / name
        input_data = path.read_bytes()
        assert len(input_data) == reference['bytes'] and sha256(input_data).hexdigest() == reference['sha256']
        expected = verification['streams']['silesia'][name]['pinned']
        files[name] = {k: observe(worker, path, prefix, input_data, expected) for k, worker in workers.items()}
        print(name, {k: round(row['page_preparation_ns_for_both_calls'] / 2e6, 2)
                     for k, row in files[name].items()}, flush=True)

    totals = {}
    for name in workers:
        rows = [per_file[name] for per_file in files.values()]
        time = sum(sum(row['encoder_ns']) for row in rows) / 2e9
        preparation = sum(row['page_preparation_ns_for_both_calls'] for row in rows) / 2e9
        totals[name] = {'encoder_seconds': time, 'preparation_seconds': preparation,
                        'other_seconds': time - preparation}
    result = {'corpus_sha256': pin, 'totals': totals, 'files': files,
              'workers': {name: sha256(path.read_bytes()).hexdigest() for name, path in workers.items()}}
    (stage / 'profiles.json').write_text(json.dumps(result, indent=2) + '\n')
    print(totals, flush=True)


if __name__ == '__main__':
    main()
