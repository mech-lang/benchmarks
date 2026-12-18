"""Additional probes using the final CLI's own standard Cargo artifacts."""
from pathlib import Path
import re
import runpy
import shlex
import subprocess
import sys
import tarfile
from support import AUX, Q, SLICE, checked, module, read, require, same, sha, write


def predicates(mech, artifacts, out):
    lib = mech / 'libraries/mechdeflate'
    text = (lib / 'mechdeflate.mec').read_bytes()
    asm = runpy.run_path(str(lib / 'assemble-level6.py'))
    defs = asm['definitions'](text)
    out.mkdir()

    def part(function, start, stop):
        body = defs[function.encode()].decode()
        a = body.index('  ' + start + ' :=')
        b = body.index('  ' + stop + ' :=', a)
        return body[a:b]

    def emit(name, entry):
        (out / (name + '.mec')).write_bytes(asm['assemble'](text, (entry + '\n').encode()))

    def wrap(name, args, result, body, value):
        emit(name, f'probe({args}) => (out<{result}>) :=\n{body}  out := {value}.\n\nprobe({args})')

    solve = 'optimal-solve-and-select'
    # Preserve the original eligibility probe. Test the actual pricing
    # decision separately with the bound and the computed price as inputs.
    args = 'seed<bool>, final-literals<bool>, length<u64>'
    eligible = part(solve, 'consider-fixed', 'model')
    wrap('first', args, 'bool', eligible, 'consider-fixed')
    visit = eligible + part(solve, 'defer', 'keep-codes') + part(solve, 'price-first', 'improving')
    wrap('visit', args + ', lower<u64>, actual<u64>', 'bool', visit, 'price-first')
    wrap('stable', 'can-repeat<bool>, length<u64>, model<[u32]>, next-costs<[u32]>', 'bool',
         part(solve, 'stable', 'more'), 'stable')
    wrap('price', 'freqs<[u32]>, length<u64>, target<u64>', 'bool', '',
         'optimal-bounded-literal-price(freqs, length, target) >= target')
    body = part('optimal-compress', 'cache-positions', 'cache')
    wrap('cache', 'n<u64>', 'u64', body, 'cache-size')
    wrap('positions', 'n<u64>', 'u64', body.splitlines(True)[0], 'cache-positions')
    wrap('nodes', 'n<u64>', 'u64', part('optimal-compress','node-capacity','nodes'), 'node-capacity')
    emit('slide', 'optimal-slide-step(remaining<u64>)')
    emit('block', 'optimal-maximum-block-end(begin<u64>, end<u64>)')
    wrap('terminal', 'bytes<[u8]>, bitbuf<u64>, bitcount<u64>, literal-only<bool>', 'u64',
         '  step := block-stream-combined-payload(bytes, bitbuf, bitcount, bytes, 0u64, 0u64, [0u64 0u64], 0u64, 0u64, literal-only, [0u32 0u32], [0u32 0u32], bytes)\n'
         '  first<u64> := step.bytes[1u64]\n',
         'first * 1000000u64 + sequence/length(step.bytes) * 100000u64 + step.bitcount * 1000u64 + step.bitbuf')
    # Exercise the actual CLI first. These diagnostic objects never enter
    # the release library. The JIT below tests source and bytecode values.
    cli = mech / 'target-closeout/release/mech'
    for path in sorted(out.glob('*.mec')):
        dest = path.with_suffix('.diagnostic')
        command = [cli,'--no-config','build',path,'--backend','cranelift','--emit','compact-artifact',
                   '--compiler-config',Q.parent/'entry-composition/compiler.mcfg','--out',dest]
        result = subprocess.run(command,cwd=mech)
        write(path.with_suffix('.command.json'),dict(argv=list(map(str,command)),sha256=sha(cli),exit=result.returncode))
        result.check_returncode()
    harness = SLICE / 'regression-harness'
    base = (harness / 'jit-proof-tests.rs').read_text().split('#[path = "$MECH/')[0]
    source = out / 'predicates.rs'
    source.write_text(base + (AUX / 'predicates.rs').read_text())
    runner = module(harness / 'run-regressions.py')
    catalog, native = runner['load_artifacts'](artifacts)
    libs = {k: runner['select'](catalog, k) for k in ('mech_gpu','mech_engine','mech_syntax','mech_core')}
    cmd = runner['RUSTC'] + ['--test', source, '-o', out / 'predicates']
    for path in sorted({str(x.parent) for x in libs.values()} | native):
        cmd += ['-L', path]
    for key, path in libs.items():
        cmd += ['--extern', f'{key}={path}']
    (out / 'build.command').write_text(shlex.join(map(str,cmd)))
    subprocess.run(cmd, cwd=mech, check=True)
    subprocess.run([out / 'predicates', '--nocapture', '--test-threads=1'], check=True)


def literal(mech, artifacts, out):
    # The 0fc7 probe refers to an older literal writer. Preserve exactly its
    # two sealed input fixtures, distinct from the production probes above.
    replay = module(SLICE / 'stored-writer/replay-literal-terminal.py')
    common = replay['COMMON']
    deps = mech / 'target-closeout/release/deps'
    libs = common['release_libraries'](deps, None)
    out.mkdir()
    probe, imports = replay['production_probe'](mech, out, artifacts, libs)
    reduced, frozen = out / 'literal-quad-writer-frontier.mec', out / 'frozen-level6.mec'
    packet = Q / 'standard-frozen-regressions/literal-forms.tar.gz'
    with tarfile.open(packet) as archive:
        for target, name, pin in [
            (reduced, 'literal_quad_writer_frontier.mec', replay['LITERAL']['REDUCED_DIGEST']),
            (frozen, 'mechdeflate_level6.mec', replay['PRECODE']['FROZEN_DIGEST'])]:
            target.write_bytes(archive.extractfile('forms/' + target.stem + '/' + name).read())
            checked(target, pin)
    mutations = out / 'mutations'
    subprocess.run([sys.executable, '-B', SLICE / 'stored-writer/literal-terminal-mutations.py',
                    reduced, mutations], check=True)
    cases = sorted(mutations.glob('*.mec'))
    same(len(cases), 5, 'negative literal cases')
    evidence = {p.name: replay['inventory_proofs'](mech, probe, p) for p in [reduced, frozen, *cases]}
    for label in ('source','decoded'):
        replay['positive'](evidence[reduced.name][label],749,9,8,0,675,694,723,[22,21],22,None,None,None)
        replay['positive'](evidence[frozen.name][label],21059,60,59,17,4891,4910,4939,[1150,1149],597,3808,53,4152)
        for case in cases:
            item = evidence[case.name][label]
            require(item['stored_writers'] and item['literal_quads'] and not item['prefixes']
                    and bool(item['terminals']) == (case.stem == 'stale-outer-result'), case.name)
    write(out / 'proof-receipt.json', dict(proofs=evidence, imported=imports, probe=sha(probe),
          dependencies={k:sha(v) for k,v in libs.items()}))


if __name__ == '__main__':
    mode, *args = sys.argv[1:]
    {'literal': literal, 'predicates': predicates}[mode](*map(Path,args))
