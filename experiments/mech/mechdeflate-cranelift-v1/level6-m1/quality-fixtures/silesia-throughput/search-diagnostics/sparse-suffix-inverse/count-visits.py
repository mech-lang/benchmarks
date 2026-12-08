"""Count exact prefix visits eliminated by the sparse inverse proof."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import zlib


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('corpus', type=Path)
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    worker = stage / 'inverse-count/worker'
    expected = json.loads((root / 'shared-history-packets/streams-checkpoint-epoch-checkpoint-epoch.json').read_text())
    manifest = (args.corpus / 'corpus.json').read_bytes()
    assert sha256(manifest).hexdigest() == expected['corpus_sha256']
    prefix = stage / 'census-prefix'
    prefix.write_bytes(b'')
    counts = ('queries', 'admitted', 'sparse', 'proved_empty', 'prefix_visits', 'avoided_visits')
    observations = {}
    totals = Counter()
    for name, record in json.loads(manifest)['files'].items():
        path = args.corpus / name
        data = path.read_bytes()
        assert len(data) == record['bytes'] and sha256(data).hexdigest() == record['sha256']
        worker_result = run([worker, path, prefix, '0', '--verify'], capture_output=True, check=True)
        stream = worker_result.stdout
        assert zlib.decompress(stream, -15) == data
        assert {'bytes': len(stream), 'sha256': sha256(stream).hexdigest()} == expected['streams']['silesia'][name]['pinned']
        lines = [line for line in worker_result.stderr.decode().splitlines() if line.startswith('inverse-counts ')]
        assert len(lines) == 1
        stats = list(map(int, lines[0].split()[1:]))
        assert len(stats) == len(counts)
        queries, admitted, sparse, proved, visits, avoided = stats
        assert queries >= admitted >= sparse >= proved
        assert visits >= avoided
        item = dict(zip(counts, stats))
        observations[name] = item
        totals.update(item)
        print(name, item, flush=True)
    output = {'corpus_sha256': expected['corpus_sha256'], 'worker_sha256': sha256(worker.read_bytes()).hexdigest(),
              'totals': dict(totals), 'per_file': observations}
    (stage / 'counts.json').write_text(json.dumps(output, indent=2) + '\n')
    print(dict(totals), flush=True)


if __name__ == '__main__':
    main()
