"""Attribute instruction samples to the frozen parser and enclosing entry."""
from bisect import bisect_right
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from shutil import copyfile
from subprocess import check_output
import tarfile

stage = Path(__file__).resolve().parent
lab = stage.parent.parent
freeze = json.loads((stage / 'source-build.json').read_text())
worker = Path(freeze['worker'])
artifact = Path(freeze['artifact'])
samples = stage / 'mech'
pins = json.loads((samples / 'pins.json').read_text())
helpers = run_path(str(lab / 'quality-round/summarize-instruction-profile.py'))
symbol_range = run_path(str(lab / 'quality-round/profile-current-match-loop.py'))['symbol_range']
assert sha256(worker.read_bytes()).hexdigest() == pins['original_sha256']
assert sha256(helpers['native_text'](worker)).hexdigest() == pins['text_sha256']
assert helpers['native_text'](worker) == helpers['native_text'](samples / 'worker')
headers = json.loads((artifact / 'regions.json').read_text())[0]['headers']
assert len(headers) == 1
symbol_names = {'parser': f'mech_compact_checked_phase_{headers[0]}', 'entry': 'mech_compact_closed_v2'}
ranges = {name: symbol_range(worker, symbol) for name, symbol in symbol_names.items()}
image_base = ranges['parser'][2]
assert ranges['entry'][2] == image_base

assembly = check_output(['/usr/bin/otool', '-tv', worker], text=True)
instructions = {int(address, 16): op.strip() for address, op in re.findall(
    r'^([0-9a-f]{16})\s+(\S.*)$', assembly, re.M
)}
offsets = sorted(instructions)
qualification = json.loads((Path(freeze['silesia_run']) / 'summary.json').read_text())
all_samples = Counter()
regions = Counter()
results = {}
for name, verification in pins['inputs'].items():
    total, leaves, images = helpers['instruction_counts']((samples / f'{name}.sample.txt').read_text(), 'worker')
    sizes = qualification['per_file'][name]['bytes']
    assert verification['verification']['bytes'] == sizes['candidate'] == sizes['libdeflate']
    ms = sum(qualification['per_file'][name]['candidate_median_ms'].values()) / 2
    mass = Counter()
    for offset, hits in leaves.items():
        address = image_base + offset
        group = next((group for group, (first, last, _) in ranges.items() if first <= address < last), 'other')
        mass[group] += hits
        all_samples[address] += ms * hits / total
    mass['other'] += total - sum(leaves.values())
    times = {group: ms * mass[group] / total for group in ('parser', 'entry', 'other')}
    regions.update(times)
    results[name] = {'samples': total, 'group_counts': dict(mass), 'measured_ms': ms,
                     'weighted_sample_ms': times, 'other_images': dict(images),
                     'instruction_counts': {hex(image_base + offset): hits for offset, hits in leaves.items()}}

def site(address, ms):
    i = bisect_right(offsets, address)
    order = offsets[max(0, i-6):i+5]
    shape = [f'{ip:#x} {instructions[ip]}' for ip in order]
    return {'address': hex(address), 'weight_ms': ms, 'at_pc': instructions.get(address), 'nearby': shape}

hottest = {
    group: [site(address, ms) for address, ms in
            sorted(((a, t) for a, t in all_samples.items() if first <= a < last),
                   key=lambda item: -item[1])[:24]]
    for group, (first, last, _) in ranges.items()
}
weights = {
    'profiled_binary_sha256': pins['original_sha256'], 'sampled_text_sha256': pins['text_sha256'],
    'weighted_sample_ms': dict(regions), 'functions': symbol_names,
    'samples_per_file': {name: data['samples'] for name, data in results.items()},
    'hot_instructions': hottest,
}
out = lab.parent / ('benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/'
                    'quality-fixtures/silesia-throughput/search-diagnostics/outlined-parser-profile')
out.mkdir()
(out / 'summary.json').write_text(json.dumps(weights, indent=2) + '\n')
with gzip.open(out / 'instructions.json.gz', 'wt', compresslevel=1) as handle:
    json.dump(results, handle)
with tarfile.open(out / 'samples.tar.gz', 'w:gz', compresslevel=1) as archive:
    for path in sorted(samples.iterdir()):
        if path.name != 'worker':
            archive.add(path, arcname=path.name)
for name in ('attribute.py', 'profile-pc.py', 'source-build.json'):
    copyfile(stage / name, out / name)
print(json.dumps({'ms': regions, 'top': {group: [item['at_pc'] for item in data[:6]]
                                       for group, data in hottest.items()}}, indent=2))
