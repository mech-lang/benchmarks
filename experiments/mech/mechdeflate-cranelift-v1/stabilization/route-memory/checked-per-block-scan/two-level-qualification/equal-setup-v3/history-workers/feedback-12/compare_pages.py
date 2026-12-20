"""Check the same 36 digests in both arms and summarize pin outcomes."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from compare import pages


def stats(x):
    percent = 100 * x["rejected"] / x["prepared"]
    return (f'{x["rejected"]:,} / {x["prepared"]:,} ({percent:.1f}%) | '
            f'{x["rejected_only"]:,} | {x["rejection_pins"]:,} | {x["unavailable_pins"]:,}')


a, keys = pages(HERE / "source")
b, other = pages(HERE / "adaptive")
if keys != other:
    raise ValueError("different cases, replications or output bytes")
print("| File | Source rejects / prepared | Only rejects | Rejected pins | Missing pins | "
      "Feedback rejects / prepared | Only rejects | Rejected pins | Missing pins |")
print("|---|" + "---:|" * 8)
for name, base in a.items():
    print(f"| {name} | {stats(base)} | {stats(b[name])} |")
