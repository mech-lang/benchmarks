"""Move a single-block loop next to its exit in an existing AArch64 layout.

The result is just an input profile. No object code or control flow is edited.
Cranelift still checks the full emitted graph and all branch and literal ranges.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def require(test, message):
    if not test:
        raise ValueError(message)


def instructions(path, symbol, length):
    symbols = subprocess.check_output(['nm', '-n', path], text=True).splitlines()
    start, = [int(s.split()[0], 16) for s in symbols
              if len(s.split()) == 3 and s.split()[1].lower() == 't'
              and s.split()[2] in (symbol, '_' + symbol)]
    lines = subprocess.check_output(['objdump', '-d', '-z', '--no-show-raw-insn',
                                     f'--start-address={start}', f'--stop-address={start + length}',
                                     path], text=True)
    body = {}
    for offset, line in re.findall(r'^\s*([0-9a-fA-F]+):[ \t]+([^\n]+)', lines, re.M):
        op, *args = line.split(' <')[0].split()
        at = int(offset, 16) - start
        require(at not in body, 'overlapping instructions')
        if op == 'b' or op.startswith('b.') or op in ('cbz', 'cbnz', 'tbz', 'tbnz'):
            target = int(args[-1], 16) - start
            body[at] = (target,) if op == 'b' else (target, at + 4)
        elif op in ('ret', 'retab', 'retaa', 'brk', 'udf'):
            body[at] = ()
        else:
            require(op not in ('br', 'blr', 'bl', 'braa', 'brab', '<unknown>'),
                    'expected a leaf with direct transfers')
            body[at] = None
    require(sorted(body) == list(range(0, length, 4)), 'incomplete leaf')
    return body


def graph(code, layout):
    extent = layout['literal_offset']
    require(extent > 0 and extent % 4 == 0 and sorted(code) == list(range(0, extent, 4)),
            'invalid leaf size')
    heads = {0}
    for at, targets in code.items():
        if targets is not None:
            heads.update(targets)
            if at + 4 < extent:
                heads.add(at + 4)
    order = layout['order']
    require(order and order[0] == 0 and sorted(order) == sorted(heads), 'block heads differ')
    require(all(h in code for h in heads), 'outside leaf')
    starts = sorted(heads)
    edges, jumps = {}, {}
    for start, end in zip(starts, starts[1:] + [extent]):
        last = code[end - 4]
        edges[start] = (end,) if last is None else last
        if start and start + 4 == end and last and len(last) == 1:
            jumps[start] = last[0]
    require(all(v in heads for row in edges.values() for v in row), 'invalid fallthrough')
    # Mirror the compiler's single hop. Chains and cycles stay intact.
    skip = {k: v for k, v in jumps.items() if v not in jumps} if layout.get('thread_jumps') else {}
    return {k: tuple(dict.fromkeys(skip.get(v, v) for v in targets))
            for k, targets in edges.items() if k not in skip}


def extra_jumps(order, edges):
    return sum(bool(edges[k]) and follow not in edges[k]
               for k, follow in zip(order, order[1:] + [None]))


def improve(layout, edges):
    """Move a loop next to an exit only if the total jump count falls."""
    complete = layout['order']
    order = [k for k in complete if k in edges]
    moves = []
    for loop in order.copy():
        if loop not in edges[loop] or len(edges[loop]) != 2:
            continue
        exit_block, = [k for k in edges[loop] if k != loop]
        end = order.index(loop) + 1
        pos = order.index(exit_block)
        if pos in (0, end):
            continue
        # Move the shortest adjacent chain ending at the latch. It must
        # start at an alternative successor of the old exit predecessor.
        predecessor = order[pos - 1]
        if exit_block not in edges[predecessor]:
            continue
        for start in range(end - 1, 0, -1):
            first = order[start]
            if first in edges[predecessor] and not start <= pos < end:
                rest = order[:start] + order[end:]
                dest = rest.index(exit_block)
                candidate = rest[:dest] + order[start:end] + rest[dest:]
                if extra_jumps(candidate, edges) < extra_jumps(order, edges):
                    moves.append(dict(chain=order[start:end], before=exit_block))
                    order = candidate
                    break
            if first not in edges[order[start - 1]]:
                break
    it = iter(order)
    expanded = [next(it) if k in edges else k for k in complete]
    require(expanded[0] == 0 and sorted(expanded) == sorted(complete), 'invalid permutation')
    return dict(layout, order=expanded), moves


def main():
    p = argparse.ArgumentParser()
    p.add_argument('object', type=Path)
    p.add_argument('symbol')
    p.add_argument('profile', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    layout = json.loads(args.profile.read_text())
    code = instructions(args.object, args.symbol, layout['literal_offset'])
    edges = graph(code, layout)
    new, moves = improve(layout, edges)
    score = lambda obj: extra_jumps([k for k in obj['order'] if k in edges], edges)
    info = dict(symbol=args.symbol, moves=moves, before=score(layout), after=score(new))
    raw = (json.dumps(new, separators=(',', ':')) + '\n').encode()
    for field, data in [('input_object', args.object.read_bytes()),
                        ('input_profile', args.profile.read_bytes()), ('output_profile', raw)]:
        info[field] = hashlib.sha256(data).hexdigest()
    with args.output.open('xb') as f:
        f.write(raw)
    print(json.dumps(info, indent=2))


if __name__ == '__main__':
    main()
