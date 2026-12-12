from hashlib import sha256
from pathlib import Path
import json
import os
import re
import subprocess
import sys

root, library = map(Path, sys.argv[1:])
trial = root / 'short-work-evaluation'
cost = 'mech_compact_numeric_3009_no_growth_composed'
matcher = 'mech_compact_numeric_475_vector'
previous_unlaid = {
    cost: root / 'native-bit-extract-trial/level12-weighted',
    matcher: root / 'level12-prefetch-matched/control',
}
symbols = (cost, matcher)
config = (library / 'compiler.mcfg').read_text()
register_profiles, layout_profiles = {}, {}
for section, pins in (('phase_block_layout', layout_profiles),
                      ('phase_register_weights', register_profiles)):
    start = config.index(f'    {section}: [\n')
    end = config.index('    ]', start)
    block = config[start:end]
    for name in symbols:
        pattern = rf'(?m)^      {{\n        symbol: :{name}\n        path: "profiles/([a-f0-9]{{64}}).json"\n        sha256: "\1"\n      }}\n'
        match = re.search(pattern, block)
        assert match, (section, name)
        pins[name] = library / 'profiles' / (match[1] + '.json')
        block = block.replace(match[0], '')
    config = config[:start] + block + config[end:]

def stage(name, text):
    path = trial / name
    path.mkdir()
    (path/'profiles').mkdir()
    for profile in (library/'profiles').glob('*.json'):
        (path/'profiles'/profile.name).symlink_to(profile.resolve())
    (path/'compiler.mcfg').write_text(text)
    return path

def emit(path, dump=None):
    env = dict(os.environ)
    suffix = ''
    if dump:
        env['MECH_TRIAL_REGISTER_DUMP'] = str(path / f'{dump}.vcode')
        suffix = '-' + dump
    command = [trial/'inspect-placement',path/'compiler.mcfg',
               library/'mechdeflate.mec',library/'native-compile-limits.json',path,'source']
    logfile = path/f'compile{suffix}.log'
    with logfile.open('wb') as log:
        result = subprocess.run(command, env=env, stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:
        print(logfile)
        print('\n'.join(line[:450] for line in logfile.read_text().splitlines()[-4:]))
        result.check_returncode()

def structure(vcode):
    parts = re.split(r'(?m)^Block (\d+)\(',vcode)
    result = []
    for index, body in zip(parts[1::2], parts[2::2]):
        origin = re.search(r'original IR block: (block\d+)', body)
        edges = re.findall(r'successor: Block (\d+)\(', body)
        assert int(index)==len(result), index
        result.append((origin[1] if origin else None,tuple(map(int, edges))))
    return result

unweighted = stage('placement-12-unweighted', config)
for name in symbols:
    emit(unweighted, dump=name)
weights = {}
for name in symbols:
    old = json.loads(register_profiles[name].read_bytes())
    saved = (unweighted/f'{name}.vcode').read_text().split(';; REGALLOC_INPUT_BEGIN\n',1)[1]
    identity = saved.split(';; REGALLOC_INPUT_END\n',1)[0]
    previous, current = map(structure,(old['expected_vcode'],identity))
    differences = [(i, a, b) for i,(a,b) in enumerate(zip(previous,current)) if a!=b]
    if previous!=current:
        print(name, len(previous), len(current), differences[:12], flush=True)
        raise SystemExit('Register profile control flow changed')
    assert len(old['block_frequencies'])==len(current)
    weights[name] = dict(expected_vcode=identity, block_frequencies=old['block_frequencies'])
    print(f'{name} retained {len(current)} register blocks', flush=True)

def profile(repo, name, data):
    payload = (json.dumps(data,separators=(',',':'))+'\n').encode()
    digest = sha256(payload).hexdigest()
    if not (repo/'profiles'/f'{digest}.json').exists():
        (repo/'profiles'/f'{digest}.json').write_bytes(payload)
    return (f'      {{\n        symbol: :{name}\n        path: "profiles/{digest}.json"\n'
            f'        sha256: "{digest}"\n      }}\n')

weighted = stage('placement-12-weighted',config)
weight_entries = ''.join(profile(weighted, name, data) for name,data in weights.items())
anchor = '    phase_register_weights: [\n'
assert config.count(anchor)==1
(weighted/'compiler.mcfg').write_text(config.replace(anchor,anchor+weight_entries))
for name in symbols:
    emit(weighted,dump=name)
    mapping = {i:i for i in range(len(weights[name]['block_frequencies']))}
    (weighted/f'{name}-register-map.json').write_text(json.dumps({'matches':mapping},indent=2)+'\n')

helper = Path(__file__).with_name('recover-placement-layout.py')
variant = weighted
for index,name in enumerate(symbols):
    target = trial / f'placement-12-layout-{index+1}'
    subprocess.run([sys.executable,'-B',helper,previous_unlaid[name],variant,
                    weighted/f'{name}-register-map.json',layout_profiles[name],target,name],check=True)
    # The additional layout maps the same weighted, unlaid machine body.
    for rel in ('diagnostic.o', *(f'{n}.vcode' for n in symbols)):
        (target/rel).symlink_to((weighted/rel).resolve())
    variant = target
for rel in ('diagnostic.o', *(f'{n}.vcode' for n in symbols)):
    (variant/rel).unlink()
emit(variant)
print(variant/'diagnostic.o', sha256((variant/'diagnostic.o').read_bytes()).hexdigest(),flush=True)
