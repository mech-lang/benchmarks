"""Vary the register preference and word pairs in the qualified native parser."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from shutil import copy2

stage = Path(__file__).resolve().parent
freeze = json.loads((stage / 'starting-qualification.json').read_text())
base = Path(freeze['artifact'])
driver = Path(freeze['compiler_driver'])
emit = run_path(str(stage.parent / 'match-extend-pairs/outline-eager.py'))['emit']

parser = ArgumentParser(description=__doc__)
parser.add_argument('mode', choices=('default-registers', 'paired-region-words'))
args = parser.parse_args()
out = stage / args.mode
out.mkdir()
copy2(base / 'fragment.mec', out / 'fragment.mec')
(out / 'program.mecb').symlink_to(base / 'program.mecb')
config = (base / 'compiler.mcfg').read_text()
config, count = re.subn(r'(MECH_COMPACT_PHASE_CAPTURE_REPORT" value: ")[^"]+',
                        lambda match: match[1] + str(out / 'capture-report'), config)
assert count == 1

if args.mode == 'default-registers':
    old = '{ name: "MECH_COMPACT_PREFER_PRESERVED_REGS" value: "root" }'
    assert config.count(old) == 1
    config = config.replace(old, '')
else:
    anchor = '  legacy: [\n'
    assert config.count(anchor) == 1
    added = '    { name: "MECH_COMPACT_PAIR_WORDS" value: "helpers" }\n'
    config = config.replace(anchor, anchor + added)
(out / 'compiler.mcfg').write_text(config)
emit(driver, out)
metadata = json.loads((out / 'native/metadata.json').read_text())
regions = metadata['checked_phase_regions']
assert len(regions) == 1 and regions[0]['headers'] == json.loads((base / 'regions.json').read_text())[0]['headers']
(out / 'regions.json').write_text(json.dumps(regions, indent=2) + '\n')
paths = dict(source=out / 'fragment.mec', settings=out / 'compiler.mcfg', canonical=out / 'program.mecb',
             program=out / 'native/program.o', worker=out / 'worker', driver=driver, control=Path(freeze['worker']))
pins = {key: sha256(path.read_bytes()).hexdigest() for key, path in paths.items()}
(out / 'build-pins.json').write_text(json.dumps(pins, indent=2) + '\n')
print(args.mode, regions, 'identical worker' if pins['worker'] == pins['control'] else 'different worker', flush=True)
