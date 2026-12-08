"""Map samples to checked native instructions and compare static code counts."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import re
import runpy
from subprocess import check_output


SYMBOLS = {
    'prefix-natural-4096': ('mech_compact_closed_v2','mech_compact_numeric_50024_vector','mech_compact_numeric_52811'),
    'prefix-natural-8192': ('mech_compact_closed_v2','mech_compact_numeric_50024_vector','mech_compact_numeric_52811'),
    'prefix-natural-1048576': ('mech_compact_closed_v2','mech_compact_numeric_59816_vector','mech_compact_numeric_60830_vector'),
}
NATIVE_LINE = re.compile(r'^([0-9a-f]{16})\s+(\S+)(?:\s+(.*))?$')


def disassemble(binary):
    lines=check_output(['/usr/bin/otool','-tv',binary],text=True).splitlines()
    return {int(m[1],16):(m[2],m[3] or '') for line in lines if (m:=NATIVE_LINE.match(line))}


def opcode_counts(code, bounds):
    start, stop, _ = bounds
    result = Counter()
    for address in range(start,stop,4):
        if address not in code:
            continue
        op,args = code[address]
        result['instructions'] += 1
        result['conditional_branches'] += op.startswith('b.') or op in ('cbz','cbnz','tbz','tbnz')
        result['ordinary_compares'] += op in ('cmp','cmn','tst','subs')
        result['conditional_compares'] += op in ('ccmp','ccmn')
        result['condition_values'] += op in ('cset','csetm','csel','csinc','csinv','csneg')
        result['stack_loads'] += op.startswith(('ldr','ldur','ldp')) and '[sp' in args
        result['stack_stores'] += op.startswith(('str','stur','stp')) and '[sp' in args
    return dict(result)


def selected_instructions(code, base, offsets):
    centers={off for _,entries in offsets[:6] for off in entries}
    addresses=sorted({base+off+delta for off in centers for delta in range(-24,28,4)})
    return [{'offset':address-base,'opcode':code[address][0],'operands':code[address][1]}
            for address in addresses if address in code]


def samples(report):
    text=report.read_text()
    total=int(re.search(r'^\s*(\d+) Thread_.*DispatchQueue_1:',text,re.M)[1])
    leaves=text.split('Sort by top of stack',1)[1].split('Binary Images:',1)[0]
    counts={symbol:int(count) for symbol,count in re.findall(r'^\s*(\S+)\s+\(in [^\n]+?\)\s+(\d+)$',leaves,re.M)}
    return total,counts


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('report',type=Path)
    cli.add_argument('baseline',type=Path)
    cli.add_argument('libdeflate',type=Path)
    cli.add_argument('candidates',nargs='*',type=Path)
    args=cli.parse_args()
    helper=runpy.run_path(str(Path(__file__).with_name('profile-current-match-loop.py')))
    bounds, offsets = helper['symbol_range'], helper['match_offsets']
    symbols=sorted({symbol for values in SYMBOLS.values() for symbol in values})
    workers={'mech':args.baseline,'libdeflate':args.libdeflate}
    codes={name:disassemble(path) for name,path in workers.items()}
    geometry={'mech':{symbol:bounds(args.baseline,symbol) for symbol in symbols},
              'libdeflate':{'deflate_compress_lazy':bounds(args.libdeflate,'deflate_compress_lazy')}}
    hot={}
    for case, symbols_in_case in SYMBOLS.items():
        hot[case]={}
        for name,selected in [('mech',symbols_in_case),('libdeflate',('deflate_compress_lazy',))]:
            report=args.report/f'{case}.{name}.sample.txt'
            total,leaf=samples(report)
            regions={}
            for symbol in selected:
                geometry_for_symbol=geometry[name][symbol]
                match=offsets(report,symbol,geometry_for_symbol)
                regions[symbol]={'sample_offsets':match,
                                 'instructions':selected_instructions(codes[name],geometry_for_symbol[0],match)}
            hot[case][name]={'main_thread_samples':total,'leaves':leaf,'regions':regions}
    static = {'baseline':{symbol:opcode_counts(codes['mech'],geo) for symbol,geo in geometry['mech'].items()}}
    for worker in args.candidates:
        code=disassemble(worker)
        static[worker.parent.name]={symbol:opcode_counts(code,bounds(worker,symbol)) for symbol in symbols}
    (args.report/'native-heat.json').write_text(json.dumps({'samples':hot,'static_counts':static},indent=2)+'\n')


if __name__=='__main__':
    main()
