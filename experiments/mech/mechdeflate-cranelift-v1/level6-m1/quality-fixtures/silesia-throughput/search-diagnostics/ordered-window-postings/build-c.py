"""Build exact C reference diagnostics for contiguous match postings."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copyfile, copytree
from subprocess import run


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('ranges', 'suffix-ranges', 'gather', 'radix'))
    cli.add_argument('--profile', action='store_true')
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    out = stage / (args.mode + ('-profile' if args.profile else ''))
    out.mkdir()
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    packed = root / 'reference-four-exact'
    allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip'
                     '/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
    copytree(packed / 'lib', out / 'lib')
    for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(packed / name, out / name)
    header = out / 'lib/hc_matchfinder.h'
    original = header.read_text()
    notice = original[:original.index(' *\t\t\t\t   Algorithm')] + ' */\n'
    render = run_path(str(stage / 'layouts.py'))['render']
    layout = 'ranges' if args.mode == 'suffix-ranges' else args.mode
    copy = render(stage / 'hc-postings.h.in', layout, args.profile)
    header.write_text(notice + copy)
    encoder = out / 'lib/deflate_compress.c'
    text = encoder.read_text()
    marker = 'hc_matchfinder_init(&c->p.g.hc_mf);'
    assert text.count(marker) == 2
    encoder.write_text(text.replace(marker, 'hc_matchfinder_init(&c->p.g.hc_mf, in_next, in_end);'))

    cc = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
          '-mmacosx-version-min=15.0', '-I', out,
          f'-DHC_POST_INVERSE={int(args.mode == "suffix-ranges")}', '-DHC_POST_SPARSE=8']
    run([*cc, '-c', encoder, '-o', out / 'encoder.o'], check=True)
    run([*cc, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', packed / 'driver.o',
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', out / 'worker'], check=True)


if __name__ == '__main__':
    main()
