#!/usr/bin/env python3
"""Single acceptance gate. Recompute every statistic even if a collector exited zero."""
import argparse
import os
import sys
import traceback
from types import SimpleNamespace
from support import PHASES, Path, read, require, same, sha, write
from workflow import observation, receipt, validate
from campaigns import level6_result, level12_result


def verify(root):
    os.environ.pop('PYTHONOPTIMIZE',None)
    dest = root/'verdict.json'
    states = dict.fromkeys(['integrity','compiler','functional','performance'],'unverified')
    from batch_v2.build import VERSION
    report = dict(states=states,overall='rejected',level12_fixture_protocol=VERSION)
    # Invalidate old success before parsing any untrusted receipts.
    write(dest,report)
    try:
        p = SimpleNamespace(**{k:Path(v) for k,v in read(root/'identity.json')['paths'].items()})
        p.run = root
        os.environ.update(CARGO_TARGET_DIR=str(p.mech/'target-closeout'),CARGO_NET_OFFLINE='true',
                          CARGO_BUILD_JOBS='1',RUSTUP_TOOLCHAIN='nightly-2026-03-03')
        identity = validate(p,PHASES[:-1],states)
        report.update(compiler=identity['compiler'],tooling=identity['tooling'],
                      cli=read(receipt(p,'build'))['result']['cli']['sha256'],
                      package=read(receipt(p,'functional'))['result']['package'],
                      receipts={phase:sha(receipt(p,phase)) for phase in PHASES[:-1]})
        report['level6'] = level6_result(p)
        report['level12'] = level12_result(p)
        same(observation(p),read(receipt(p,'performance'))['result'][-1],'post-verification')
        same(report['receipts'],{k:sha(receipt(p,k)) for k in PHASES[:-1]},'receipt change')
        passed = all(report[name]['passed'] for name in ('level6','level12'))
        states['performance'] = 'passed' if passed else 'failed'
        require(not report['level12']['zero_ticks'], 'zero individual timing in Level 12 full data')
        require(not level12_result(p,True)['zero_ticks'], 'zero individual timing in Level 12 smoke data')
        if passed:
            report['overall'] = 'accepted'
        code = 0 if passed else 2
    except Exception as error:
        states['integrity']='failed'
        report['reason']=str(error)
        traceback.print_exc()
        code=1
    write(dest,report)
    print(states,report['overall'])
    return code


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    args = parser.parse_args()
    require(args.root.is_absolute() and args.root.is_dir(),'absolute run directory required')
    sys.exit(verify(args.root.resolve()))
