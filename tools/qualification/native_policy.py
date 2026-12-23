"""Workload requirements that must survive native compilation and import."""
import collections
import re
import subprocess


def required_environment(benchmark):
    # The game requires a division and real-valued comparison per random draw.
    # Disable the normally valid integer-threshold substitution for this task.
    return {'MECH_CONTROL_EXACT_FLOAT_COMPARE': '0'} if benchmark == 'fasta' else {}


def floating_work(obj):
    text = subprocess.check_output(['otool', '-tv', str(obj)], text=True)
    counts = collections.Counter(re.findall(r'\b(fdiv|fcmp|fcmpe|fcmgt|fcmge|fcmeq|fcmle|fcmlt)\b', text))
    return dict(divisions=counts['fdiv'], comparisons=sum(counts.values())-counts['fdiv'])


def check_recipe(benchmark, program, obj=None):
    for key, value in required_environment(benchmark).items():
        if program.get('environment', {}).get(key) != value:
            raise ValueError(f'{benchmark} requires {key}={value}')
    if benchmark == 'fasta':
        counts = program.get('floating_work', {})
        if not all(isinstance(counts.get(k), int) and counts[k] > 0 for k in ('divisions','comparisons')):
            raise ValueError('fasta requires floating division and comparison instructions')
        if obj is not None and counts != floating_work(obj):
            raise ValueError('fasta object differs from recorded disassembly')
