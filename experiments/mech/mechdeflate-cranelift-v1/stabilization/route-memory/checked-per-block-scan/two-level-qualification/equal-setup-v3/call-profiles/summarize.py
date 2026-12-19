"""Attribute sampled instruction addresses. No measured time comes from the sampler."""
from collections import Counter,defaultdict
import csv
from pathlib import Path
import sys

def category(name):
    if "mech_compact_closed" in name or "mech_compact_numeric" in name:
        return "generated"
    if "requirements" in name or "production_required" in name:
        return "requirements"
    if "ManagedMemory" in name or "memory_runtime" in name:
        return "budget"
    if "with_heap" in name or "try_with_private_scratch" in name or "discard_private" in name:
        return "heap"
    if "memmove" in name or "memset" in name or "memcpy" in name:
        return "copies"
    if "_mi_" in name or "allocate" in name or "take_u8_owned" in name:
        return "alloc"
    return "other"

folder = Path(sys.argv[1])
with Path(sys.argv[2]).open() as f:
    fixed = {(r["level"],r["case"]):float(r["mech_ns"]) for r in csv.DictReader(f)
             if r["policy"]=="reuse"}
by_case = defaultdict(Counter)
with (folder/"symbols.csv").open() as f:
    for r in csv.DictReader(f):
        by_case[r["level"],r["case"]][category(r["symbol"])]+=int(r["samples"])
print("|Level|Case|Total ns|Requirements|Heap|Budget|Allocation|Copies|Generated|Other|")
print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for k,c in by_case.items():
    assert sum(c.values())==6000
    total = fixed[k]
    print("|"+"|".join([*k, f"{total:.1f}", *[f"{total*c[name]/6000:.1f}" for name in
        ["requirements","heap","budget","alloc","copies","generated","other"]]])+"|")
