"""Build diagnostic copies of the runtime. Leave the compiler and recipe checkout untouched."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from support import checked, same, sha, write

def replace(path,key,text):
    original=path.read_text()
    same(original.count(key),1,'probe anchor')
    path.write_text(original.replace(key,text))


def build(mode,repo,host,package,peers,out):
    same(mode,'trace','diagnostic variant')
    out.mkdir()
    gpu = repo/'hosts/gpu'
    root = out/'gpu'
    shutil.copytree(gpu/'src',root/'src')
    (root/'Cargo.toml').write_text((gpu/'Cargo.toml').read_text().replace('path = "../../src/',
        'path = "'+str(repo)+'/src/').replace('path = "../terminal"','path = "'+str(repo)+'/hosts/terminal"'))
    for folder in ('tests','examples','fixtures'):
        (root/folder).symlink_to(gpu/folder,target_is_directory=True)
    native = root/'src/native_artifact'
    runtime = native/'compact_runtime'
    file = native/'program/compact_invocation/invoke.rs'
    key = '        let port = self.contract.output();'
    replace(file,key,'''        eprintln!("heap {} {} {} {} {} {} {} {}", heap.parallel_batches, heap.parallel_peak_workers,
            heap.counters.payload_requests,heap.counters.requested_payload_bytes,heap.counters.zeroed_bytes,
            heap.counters.peak_payload_bytes,heap.counters.initialized_bytes_copied,work.used());
''' + key)
    file = runtime/'mod.rs'
    key='        let mapped = mapping.is_some();'
    replace(file,key,key+'''
        if bytes>=16384 { eprintln!("backing {} {} {} {}",bytes,stride,zeroed,mapped); }''')
    # Give Cargo one cache for all relinks. Record the complete change in each copy.
    (out/'src').mkdir()
    shutil.copyfile(host/'after/runtime.rs',out/'src/lib.rs')
    shutil.copyfile(host/'Cargo.lock',out/'Cargo.lock')
    manifest=(host/'Cargo.toml').read_text().replace(os.path.relpath(repo,host),str(repo))
    manifest=manifest.replace(str(gpu),'gpu').replace('[workspace]', '[workspace]\nexclude = ["gpu"]')
    (out/'Cargo.toml').write_text(manifest)
    env = os.environ | dict(CARGO_TARGET_DIR=str(host/'target'),CARGO_BUILD_JOBS='1',
             MECH_INLINE_OWNER_RECORDS='12',CARGO_NET_OFFLINE='true')
    def run(tag,args):
        write(out/(tag+'.json'),list(map(str,args)))
        with (out/(tag+'.log')).open('xb') as f:
            subprocess.run(args,cwd=out,env=env,check=True,stdout=f,stderr=subprocess.STDOUT)
    run('build',['cargo','+nightly-2026-03-03','build','--release','--offline','--message-format=json'])
    inputs=[checked(package/'build/program.o','51fca9d1ffb565aefecbe02b22acaab4d2bba57b6d0c3f82b2ea76ade5ae4fef'),
            checked(package/'levels/6/program.o','e5ee472ea52ae2f96da4988c68889558c6212600ba28681f85c07094222a1958'),
            host/'allocator.o',host/'target/release/libmech_compact_library_host.a',
            peers/'encoder.o',peers/'libdeflate-arm.o',peers/'libdeflate-alloc.o']
    source = Path(__file__).parent/'trace.c'
    run('link',['cc','-O2','-Werror','-Wall','-Wextra','-std=c11','-I'+str(package/'include'),
             '-I'+str(peers),source,*inputs,'-o','probe','-lpthread','-liconv','-lresolv','-lz'])
    write(out/'receipt.json',dict(mode=mode,binary=sha(out/'probe'),inputs={str(f):sha(f) for f in
        [*inputs,source,Path(__file__),out/'src/lib.rs',runtime/'mod.rs',runtime/'indexed_history.rs',
         runtime/'owner_registry.rs',native/'program/compact_invocation/invoke.rs']}))
    print(mode,sha(out/'probe'),flush=True)


if __name__=='__main__':
    build(sys.argv[1],*(Path(x).resolve() for x in sys.argv[2:]))
