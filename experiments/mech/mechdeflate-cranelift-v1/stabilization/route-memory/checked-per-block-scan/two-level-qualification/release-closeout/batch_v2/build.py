"""Build new clocks around the original object code. Never rewrite a retained worker."""
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from support import (BASE, HIST, blob, checked, files, read, require, retained, same,
                     sha, write)

HERE = Path(__file__).resolve().parent
VERSION = 'mechdeflate.level12.fixture-batch.v2'
LEGACY = BASE.parents[2] / ('archive/compiler/mech-pr-995-be392dedfe/source/benchmarks/'
    'mech-deflate/native-profile/native-compact-20261116/evidence/minimal-deployment')
ROLES = ('archive', 'F', 'roc', 'libdeflate')
PINS = '8e7ac3593ab1a5d6ae1b6dc0f429289492e20974ff051211fdc1a9ef06b39be0'
NIGHTLY = ['rustc', '+nightly-2026-03-03', '--edition=2024', '-C', 'opt-level=3', '-D', 'warnings']


def plan(dest, package):
    archive = package / 'lib/libmechdeflate.a'
    recipe, receipt = [read(HIST / (n + '.json')) for n in ('recipe', 'rebuild_receipt')]
    checked(HIST/'recipe.json', receipt['recipe_sha256'])
    expected = receipt['artifacts']
    metadata = read(checked(dest/'metadata.json',expected['metadata.json']))
    same((metadata['input_words'],metadata['output_words']), (12,6),'F signature')
    same([(x['input_offset'],x['name'],x['type']['words']) for x in metadata['inputs']],
         [(0,'mech-source-input-696e707574',6),(6,'mech-source-input-6f7574707574',6)],'F ports')
    checked(dest/'program.o',expected['program.o'])
    checked(dest/'mimalloc.o',receipt['allocator_sha256'])
    for name in ('roc_encoder','roc_header','mimalloc','c_encoder','c_header','c_alloc','c_arm'):
        pin = read(checked(LEGACY/'input-pins.json', PINS))[name]
        checked(dest/pin['filename'],pin['sha256'])
    for name in ('deploy.h','roc.c'):
        retained(LEGACY/'source'/name)
    checked(dest/'pinned_allocator.rs',retained(BASE/'support/pinned_allocator.rs'))
    checked(dest/'control.rs',sha(HERE/'control.rs'))
    checked(dest/'libmech_gpu.rlib', receipt['runtime_sha256'])
    commands = [
        NIGHTLY+['control.rs','--crate-type','staticlib','--extern','mech_gpu=libmech_gpu.rlib',
                 '-o','libcontrol.a']]
    cc = ['/usr/bin/clang','-O2','-std=c11','-Wall','-Wextra','-Werror','-I.', '-I'+str(LEGACY/'source')]
    for role, macro, objects in [
        ('archive','PUBLIC',['-I'+str(package/'include'),str(archive),'-liconv','-lresolv']),
        ('F','HISTORY',['libcontrol.a','program.o','mimalloc.o','-liconv','-lresolv']),
        ('roc','ROC',['encoder.a','mimalloc.o']),
        ('libdeflate','PEER',['encoder.o','libdeflate-alloc.o','libdeflate-arm.o','mimalloc.o'])]:
        commands.append(cc+['-D'+macro,str(HERE/'worker.c'),*objects,'-lz','-Wl,-map,'+role+'.map','-o',role])
    return dict(protocol=VERSION, archive=sha(archive), header=sha(package/'include/mechdeflate.h'),
                f_revision=receipt['source_commit'], f_recipe=receipt['recipe_sha256'],
                inline_records=recipe['inline_owner_records'], sources=files(HERE), commands=commands)


def binding(dest, package):
    record = read(dest/'binding.json')
    expected = plan(dest, package)
    for role, name in zip(ROLES, [str(package/'lib/libmechdeflate.a'),'program.o','encoder.a','encoder.o']):
        text = (dest/(role+'.map')).read_bytes().split(b'# Sections:',1)[0]
        require(name.encode() in text and b'worker-' in text, role+' link map')
    inventory = files(dest)
    inventory.pop('binding.json')
    same(record,dict(expected, artifacts=inventory),'batch build')
    ids = {name:inventory[name] for name in ROLES}
    same(len(set(ids.values())),4,'distinct worker images')
    return dict(protocol=VERSION, sha256=sha(dest/'binding.json'), workers=ids)


def build(dest, package, rebuilt):
    dest.mkdir()
    pins = read(checked(LEGACY/'input-pins.json', PINS))
    for name in ('roc_encoder','roc_header','mimalloc','c_encoder','c_header','c_alloc','c_arm'):
        pin = pins[name]
        content = gzip.decompress((LEGACY/pin['archive']).read_bytes())
        same(blob(content),pin['sha256'],name)
        (dest/pin['filename']).write_bytes(content)
    for name in ('program.o','metadata.json'):
        shutil.copyfile(rebuilt/'word-mismatch-order/bound'/name,dest/name)
    shutil.copyfile(rebuilt/'libmech_gpu_runtime.rlib',dest/'libmech_gpu.rlib')
    shutil.copyfile(BASE/'support/pinned_allocator.rs', dest/'pinned_allocator.rs')
    shutil.copyfile(HERE/'control.rs',dest/'control.rs')
    record = plan(dest,package)
    for i,cmd in enumerate(record['commands']):
        env = os.environ | {'MECH_INLINE_OWNER_RECORDS':str(record['inline_records'])}
        with (dest/f'build-{i}.log').open('xb') as out:
            subprocess.run(cmd,cwd=dest,env=env,stdout=out,stderr=subprocess.STDOUT,check=True)
    write(dest/'binding.json',dict(record,artifacts=files(dest)))
    print(json.dumps(binding(dest,package)))


if __name__ == '__main__':
    build(*(Path(x).resolve() for x in sys.argv[1:]))
