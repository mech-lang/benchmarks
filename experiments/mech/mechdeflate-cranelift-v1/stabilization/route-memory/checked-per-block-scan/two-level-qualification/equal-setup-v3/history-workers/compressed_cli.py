"""Run the v3 preflight with a gzip-backed compiler path on space-limited hosts."""
import argparse
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import qualify as q


class Compiler:
    def __init__(self, path):
        self.path = path

    def open(self, mode):
        if mode != "rb":
            raise ValueError("compiler binary is read-only")
        return gzip.open(self.path, mode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze", "collect"])
    parser.add_argument("plan", type=Path)
    parser.add_argument("--compiler", required=True, type=Path)
    parser.add_argument("--worker", required=True, type=Path)
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    pin = q.freeze(args.worker, Compiler(args.compiler))
    if args.action == "freeze":
        with args.plan.open("x") as f:
            json.dump(pin, f, sort_keys=True, indent=2)
            print(file=f)
        return 0
    q.require(pin == json.loads(args.plan.read_bytes()), "unfrozen build or host")
    q.collect(args.output, args.worker, args.inputs, pin)
    return q.report(args.output, pin)


if __name__ == "__main__":
    sys.exit(main())
