"""Repeat both length orders on one later pinned worker in a new directory."""
from pathlib import Path
import subprocess
import sys
import probe


def collect(base, out):
    pins = (probe.HERE / 'pins.txt').read_text().splitlines()
    paths = probe.workers(base)
    out.mkdir()
    for order in probe.PASSES:
        cases = probe.cases(order)
        packets = b''.join(packet for packet, _ in cases)
        digest = probe.hashlib.sha256(packets).hexdigest()
        probe.q.require(f'{order} {len(cases)} {digest}' in pins, 'inputs')
        for label, path in paths.items():
            with (out / f'{order}-{label}.txt').open('xb') as raw:
                subprocess.run([path], input=packets, stdout=raw, check=True)
    probe.workers(base)


if __name__ == '__main__':
    operation, label, source, dest = sys.argv[1:]
    if not label.isalnum():
        raise ValueError(label)
    probe.BUILDS = (label,)
    {'collect': collect, 'replay': probe.replay}[operation](Path(source), Path(dest))
