"""Sample both frozen Level 6 workers on three sizes of natural text."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import PIPE, Popen, run
import json


def sample(worker, case, calls, output):
    arguments = [worker, case['input'], case['prefix'], str(case['capacity'])]
    with Popen(arguments, stdin=PIPE, stdout=PIPE) as process:
        try:
            assert process.stdout.readline() == b'READY\n'
            process.stdin.write(b'5\n')
            process.stdin.flush()
            assert process.stdout.readline()
            process.stdin.write(f'{calls}\n'.encode())
            process.stdin.flush()
            sampled = run(['/usr/bin/sample', str(process.pid), '2', '1', '-file', output],
                          capture_output=True, text=True)
            assert sampled.returncode == 0, sampled.stderr
            elapsed, output_bytes = map(int, process.stdout.readline().split())
            process.stdin.write(b'0\n')
            process.stdin.flush()
            assert process.wait() == 0
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait()
    return {'calls': calls, 'elapsed_ns': elapsed, 'output_bytes_with_prefix': output_bytes}


def main():
    parser = ArgumentParser(__doc__)
    for path in ('fixture_inventory', 'mech_worker', 'libdeflate_worker', 'prior_forward', 'output'):
        parser.add_argument(path, type=Path)
    parser.add_argument('--focus', nargs='+', default=('prefix-natural-4096', 'prefix-natural-32768', 'prefix-natural-1048576'))
    parser.add_argument('--mech-only', action='store_true')
    args = parser.parse_args()
    fixtures = {row['name']: row for row in json.loads(args.fixture_inventory.read_bytes())}
    paired = json.loads(args.prior_forward.read_bytes())
    actors = {'mech': args.mech_worker.resolve()}
    if not args.mech_only:
        actors['libdeflate'] = args.libdeflate_worker.resolve()
    pins = {'actors': {label: sha256(worker.read_bytes()).hexdigest() for label, worker in actors.items()},
            'fixtures': {}}
    args.output.mkdir(exist_ok=True)
    for name in args.focus:
        case = fixtures[name]
        observation = pins['fixtures'][name] = {'sha256': case['input_sha256'], 'actors': {}}
        for label, worker in actors.items():
            prior_label = 'candidate' if label == 'mech' else label
            ns = paired[name]['median_ns_per_call'][prior_label]
            calls = round(3_300_000_000 / ns)
            output = args.output / f'{name}.{label}.sample.txt'
            if output.is_file():
                raise FileExistsError(output)
            result = observation['actors'][label] = sample(worker, case, calls, output)
            print(name, label, calls, result['elapsed_ns'] / 1e9, flush=True)
    (args.output / 'pins.json').write_text(json.dumps(pins, indent=2) + '\n')


if __name__ == '__main__':
    main()
