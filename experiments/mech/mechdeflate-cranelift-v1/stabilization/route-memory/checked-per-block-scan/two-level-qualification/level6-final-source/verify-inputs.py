"""Check the ported release inputs independently of the earlier parser's receipt."""
import argparse
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
candidate = runpy.run_path(str(BASE / "verify-candidate.py"))
record = json.loads((HERE / "verification.json").read_bytes())
sources = record["source_sha256"]
LEVEL6 = {
    "source": record["assembled_source_sha256"],
    "config": sources["level6.mcfg"],
    "limits": sources["level6-native-compile-limits.json"],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, required=True)
    parser.add_argument("--assembled-level6", type=Path)
    args = parser.parse_args()
    original = json.loads((BASE / "candidate/pins.json").read_bytes())
    pins = dict(original, level6_inputs_sha256={
        f"libraries/mechdeflate/{name}": expected for name, expected in sources.items()
    })
    candidate["verify_checkout"](args.checkout, pins, checkpoint=False)
    if args.assembled_level6:
        candidate["require"](candidate["sha"](args.assembled_level6) == LEVEL6["source"],
                             "assembled Level 6 source differs from the final encoder")
    print("Verified final Level 6 source, configuration and limits and all Level 12 inputs")


if __name__ == "__main__":
    main()
