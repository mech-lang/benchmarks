"""Build timing-only variants of the pinned native Blood programs."""
import argparse
import fcntl
import json
from pathlib import Path
import shutil
import subprocess

from blood_run import COMPILER, INPUTS, ORDER, PACKET, RELEASE, ROOT, inspect
from lean_run import atom, sha

SNAPSHOT = PACKET / 'native-v1/20261223-02'


def timed_source(name, source):
    """Bracket work and output, keeping the source's normal return status."""
    code = source.splitlines()
    entry, = (i for i, line in enumerate(code) if line.startswith('pub fn main()'))
    start = entry + 1
    boundary = 'before input and computation'
    if name not in INPUTS:
        if 'std.sys.Env.arg(0)' not in code[start]:
            raise ValueError('Unexpected argument parser')
        start += 1
        boundary = 'after numeric argument parsing'
    if name == 'nbody':
        start = code.index('    let initial = energy(b)', start)
        boundary = 'after initial-state setup, before first energy observation'
    if code[-1] != '}':
        raise ValueError('Expected main as the final function')
    stop = len(code) - 1
    if '-> u8' in code[entry]:
        if code[-2] == '    if emit(data[..used], table)? { 0 } else { 1 }':
            code[-2] = '    let exitCode: u8 = ' + code[-2].strip()
            code.insert(-1, '    exitCode')
        elif code[-2] != '    0':
            raise ValueError('Unexpected exit expression')
        stop = len(code) - 2
    code[stop:stop] = [
        '    let elapsedNs: u64 = std.perf.now_ns() - startNs',
        '    std.sys.Stdio.eprintln("BLOOD_AOT_EXECUTION_NS $elapsedNs")',
    ]
    code.insert(start, '    let startNs: u64 = std.perf.now_ns()')
    return '\n'.join(code) + '\n', boundary + ' through final stdout write'


def build(compiler, upstream, dest):
    pins = json.loads((SNAPSHOT / 'toolchain.json').read_text())
    if (sha(compiler) != COMPILER or pins['compiler_sha256'] != COMPILER
            or pins['revision'] != RELEASE or pins['regex_tree'] != inspect(
                'git', '-C', upstream, 'rev-parse', RELEASE + ':pkg/regex')):
        raise ValueError('Expected the pinned compiler and library sources')
    dest.mkdir(parents=True, exist_ok=False)
    workspace = dest / 'regex'
    workspace.mkdir()
    shutil.copy(PACKET / 'manifests/workspace.blood', workspace / 'workspace.blood')
    archive = subprocess.check_output(['git', '-C', upstream, 'archive', RELEASE, 'pkg/regex', 'pkg/verify'])
    subprocess.run(['tar', '-xf', '-', '-C', workspace], input=archive, check=True)
    probes = dict(schema='blood-compiled-execution-build.v1', compiler_sha256=COMPILER,
                  revision=RELEASE, regex_tree=pins['regex_tree'], programs={})
    for name in ORDER:
        p = pins['profiles']['fast-' + name]
        source, manifest = ROOT / p['source'], ROOT / p['manifest']
        if sha(source) != p['source_sha256'] or sha(manifest) != p['manifest_sha256']:
            raise ValueError(f'Source or manifest changed for {name}')
        pkg = workspace / 'app' if name == 'regexredux' else dest / manifest.stem
        (pkg / 'src').mkdir(parents=True, exist_ok=True)
        shutil.copy(manifest, pkg / 'package.blood')
        instrumented, boundary = timed_source(name, source.read_text())
        entry = pkg / 'src/main.blood'
        entry.write_text(instrumented)
        out = dest / name
        out.mkdir()
        shutil.copy(entry, out / 'probe.blood')
        command = [compiler, 'build', '--release', '--opt', '3', '-o', out / 'app']
        subprocess.run(command, cwd=pkg, check=True, timeout=300)
        probes['programs'][name] = dict(
            source=p['source'], source_sha256=sha(source), manifest=p['manifest'],
            manifest_sha256=sha(manifest), probe_source_sha256=sha(entry),
            binary_sha256=sha(out / 'app'), measurement_boundary=boundary,
            cwd='$PROBES/' + pkg.relative_to(dest).as_posix(),
            command=['$BLOOD/blood', *command[1:-1], f'$PROBES/{name}/app'])
    atom(dest / 'probes.json', probes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ['compiler', 'upstream', 'dest']:
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    with open('/tmp/mech-clbg-timing.lock', 'a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.compiler.resolve(), args.upstream.resolve(), args.dest.resolve())
