"""Archive the checked parser region and the eager extender build inputs."""
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import tarfile

stage = Path(__file__).resolve().parent
lab = stage.parent.parent
out = lab.parent / ('benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/quality-fixtures/'
                    'silesia-throughput/search-diagnostics/match-extend-pairs')
artifact = stage / 'pair-eager-outlined'
pins = json.loads((artifact / 'build-pins.json').read_text())
with tarfile.open(out / 'outlined-inputs.tar.gz', 'w:gz', compresslevel=1, dereference=True) as archive:
    for name, key in (('fragment.mec', 'source'), ('compiler.mcfg', 'settings'), ('program.mecb', 'canonical'),
                      ('regions.json', None), ('build-pins.json', None)):
        path = artifact / name
        if key:
            assert sha256(path.read_bytes()).hexdigest() == pins[key]
        archive.add(path, arcname=f'pair-eager-outlined/{name}')
for name in ('outline-eager.py', 'map-parser.py', 'package-outlined.py'):
    copyfile(stage / name, out / name)
copyfile(stage / 'regional-layout/matched-boundaries.json', out / 'matched-boundaries.json')
