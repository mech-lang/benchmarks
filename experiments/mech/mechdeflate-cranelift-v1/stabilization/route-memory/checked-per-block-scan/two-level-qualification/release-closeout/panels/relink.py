"""Development-only host A/B. Both variants use identical emitter objects and dependencies."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from support import checked, files, sha, write, require

def run(pinned, proposed, package, reference, out):
    out.mkdir()
    obj = [checked(package/name,d) for name,d in [
        ('build/program.o','51fca9d1ffb565aefecbe02b22acaab4d2bba57b6d0c3f82b2ea76ade5ae4fef'),
        ('levels/6/program.o','e5ee472ea52ae2f96da4988c68889558c6212600ba28681f85c07094222a1958')]]
    peers = [checked(reference/(name+'.o'),d) for name,d in zip(
        ('encoder','libdeflate-alloc','libdeflate-arm'),
        ('fd35728446cd309af78c9334d8af6539810f099b8e764bc769b852980441f726',
         'd54cc202e299bcd92c533638846c979348dc9a5b947c95f150d31434e9ba232d',
         '1294dffb8fc3dcde0298edcb15c2314e630c17cdb9f7f1b7de1790cb27aaa7ad'))]
    env = os.environ | dict(CARGO_BUILD_JOBS='1',MECH_INLINE_OWNER_RECORDS='12',CARGO_NET_OFFLINE='true',
                            CARGO_TARGET_DIR=str(out/'target'))
    def call(label,*args):
        args = list(map(str,args))
        write(out/(label+'.json'),args)
        with (out/(label+'.log')).open('xb') as sink:
            subprocess.run(args,cwd=out,stdout=sink,stderr=subprocess.STDOUT,check=True,env=env)
    allocator = proposed/'libraries/mechdeflate/vendor/mimalloc'
    call('allocator','cc','-O3','-DNDEBUG','-DMI_STATIC_LIB','-I',allocator/'include','-c',
         allocator/'src/static.c','-o','allocator.o')
    path = os.path.relpath(proposed,out)
    (out/'Cargo.toml').write_text(f'''[package]
name = "mech-compact-library-host"
version = "0.0.0"
edition = "2024"
publish = false

[workspace]

[lib]
crate-type = ["staticlib"]

[dependencies]
mech_core = {{ package = "mech-core", path = "{path}/src/core", default-features = false, features = [] }}
mech_gpu = {{ package = "mech-gpu", path = "{path}/hosts/gpu", default-features = false, features = ["canonical-native-program-runtime"] }}

[patch.crates-io]
mech-core = {{ path = "{path}/src/core" }}
mech-gpu = {{ path = "{path}/hosts/gpu" }}
mech-syntax = {{ path = "{path}/src/syntax" }}
''')
    shutil.copyfile(proposed/'Cargo.lock',out/'Cargo.lock')
    (out/'src').mkdir()
    for variant,root in [('before',pinned),('after',proposed)]:
        folder = out/variant
        (folder/'lib').mkdir(parents=True)
        shutil.copytree(package/'include',folder/'include')
        src = root/'src/cli/commands/build_compact'
        template = (src/'library_runtime.rs').read_text()
        # Use the same generated match arm as the compiler under test.
        line, = [l.strip() for l in (src/'library.rs').read_text().splitlines() if '6 => (&{symbol}' in l]
        arm = line.split('"')[1].format(symbol='mech_compact_mechdeflate_l6_v2',input=0,prefix=1)
        runtime = (template.replace('PACKAGE_LEVELS','all()').replace('MODULE_SYMBOL','mech_compact_mechdeflate_v2')
                   .replace('INPUT_INDEX','0').replace('PREFIX_INDEX','1')
                   .replace('// PACKAGE_EXTRA_MODULE','static mech_compact_mechdeflate_l6_v2: NativeCompactModule;')
                   .replace('// PACKAGE_LEVEL_ARM',arm).replace('PACKAGE_NAME','mechdeflate'))
        (folder/'runtime.rs').write_text(runtime)
        (out/'src/lib.rs').write_text(runtime)
        call(variant+'-cargo','cargo','+nightly-2026-03-03','build','--release','--offline','--message-format=json')
        archive = folder/'lib/libmechdeflate.a'
        call(variant+'-libtool','libtool','-static','-o',archive,
             'target/release/libmech_compact_library_host.a','allocator.o',*obj)
        for driver,file in [('matched',Path(__file__).resolve().parent/'matched.c'),
                            ('test',proposed/'libraries/mechdeflate/tests/production-consumer.c')]:
            call(variant+'-link-'+driver,'cc','-std=c11','-O2','-Wall','-Wextra','-Werror',
                 '-I'+str(folder/'include'),'-I'+str(reference),file,
                 *(peers if driver=='matched' else []),archive,'-liconv','-lresolv','-lz','-pthread',
                 '-Wl,-map,'+str(folder/(driver+'.map')),'-o',folder/driver)
        call(variant+'-test',folder/'test')
        write(out/(variant+'-inventory.json'),dict(files=files(folder),obj=[sha(f) for f in obj],
             peers=[sha(f) for f in peers],allocator=sha(out/'allocator.o')))
        print(variant,sha(archive),flush=True)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
