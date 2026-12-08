"""Check whether the existing Cranelift prefetch pass covers this build."""

from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2
from subprocess import STDOUT, run

stage = Path(__file__).resolve().parent
lab = stage.parent.parent
reference = json.loads((stage / 'starting-qualification.json').read_text())
artifact = Path(reference['artifact'])
driver = Path(reference['compiler_driver'])
output = stage / 'prefetch'
output.mkdir()
profile = (artifact / 'compiler.mcfg').read_text()
flags = ('MECH_PREFETCH_PRIVATE_WRITES', 'MECH_PREFETCH_SECOND_PRIVATE_WRITE',
         'MECH_ARM64_REUSE_PREFETCH_BASES')
assert not any(flag in profile for flag in flags)
end = profile.rindex('  ]')
prefetch_profile = profile[:end] + ''.join(
    f'    {{ name: "{flag}" value: "1" }}\n' for flag in flags
) + profile[end:]
(output / 'compiler.mcfg').write_text(prefetch_profile)
copy2(artifact / 'program.mecb', output / 'program.mecb')
native = output / 'native'
with (output / 'emit.log').open('w') as log:
    run(['python3', '-B', driver.parent / 'emit.py', output, native, '--driver', driver],
        cwd=lab, stdout=log, stderr=STDOUT, check=True)
original_object = (artifact / 'native/program.o').read_bytes()
candidate_object = (native / 'program.o').read_bytes()
record = {
    'added_flags': flags, 'object_identical': original_object == candidate_object,
    'reference_object_sha256': sha256(original_object).hexdigest(),
    'prefetch_object_sha256': sha256(candidate_object).hexdigest(),
    'canonical_sha256': sha256((output / 'program.mecb').read_bytes()).hexdigest(),
    'profile_sha256': sha256(prefetch_profile.encode()).hexdigest(),
}
with (output / 'pins.json').open('w') as handle:
    json.dump(record, handle, indent=2)
    handle.write('\n')
print(record)
if not record['object_identical']:
    suite = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = suite / 'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    with (output / 'link.log').open('w') as log:
        run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
             lab / 'fixture-host.o', lab / 'fixture-mech.a', native / 'program.o',
             allocator, '-o', output / 'worker'], cwd=lab, stdout=log, stderr=STDOUT, check=True)
