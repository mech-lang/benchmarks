"""Count stack memory operations and comparisons in the emitted object, excluding alignment NOPs."""
import csv
import re
import subprocess
import sys
from pathlib import Path


def read(path):
    result = {}
    instructions = None
    code = subprocess.check_output(["objdump","--no-show-raw-insn","-d",str(path)], text=True)
    for line in code.splitlines():
        label = re.fullmatch(r"[0-9a-f]+ <([^>]+)>:", line)
        if label:
            name = label.group(1)
            if name.startswith("_mech_compact_numeric_") or name == "_mech_compact_closed_checked":
                instructions = result[name] = []
            else:
                instructions = None
        elif instructions is not None:
            body = re.fullmatch(r"\s*([0-9a-f]+):\s+(\S+)(.*)", line)
            if body and body.group(2) != 'nop':
                instructions.append((body.group(2), body.group(3).strip().split(' <')[0]))
    return result


def summary(code):
    return (len(code),
            sum(op in ('cmp','cmn','ccmp','ccmn') for op, args in code),
            sum(op.startswith('b.') or op in ('cbz','cbnz','tbz','tbnz') for op, args in code),
            sum(op.startswith(('ld','st')) and '[sp' in args for op, args in code))


if __name__ == "__main__":
    base, candidate = map(read, sys.argv[1:])
    def align(funcs):
        phases = {k.removesuffix("_vector"): k for k in funcs}
        if len(phases) != len(funcs):
            raise ValueError("ambiguous phase mapping")
        return phases
    old, new = map(align, [base, candidate])
    if set(old) != set(new):
        raise ValueError(set(old).symmetric_difference(new))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["phase", "candidate_phase", *(f"{label}_{metric}" for label in ["base","candidate"]
                   for metric in ["instructions","comparisons","conditional_branches","stack_accesses"])])
    for phase, name in old.items():
        current = new[phase]
        writer.writerow([name, current, *summary(base[name]), *summary(candidate[current])])
