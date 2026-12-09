"""Copy one immutable direct replay receipt without its executables or packages."""

import argparse
import gzip
from pathlib import Path
import shutil

DIRECTORIES = ("frozen", "scan-work", "stored-writer", "dynamic-header", "literal-quad")
ARCHIVE_LOGS = ("alphabet-link-map.txt",)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    args.receipt.mkdir()
    shutil.copyfile(args.capture / "frozen.exit", args.receipt / "frozen.exit")
    for name in DIRECTORIES:
        original = args.capture / name
        if not original.is_dir():
            continue
        dest = args.receipt / name
        dest.mkdir()
        for path in sorted(original.iterdir()):
            if not path.is_file() or path.suffix == ".mec":
                continue
            target = dest / path.name
            if path.suffix == ".stderr" or path.name in ARCHIVE_LOGS:
                target.with_suffix(target.suffix + ".gz").write_bytes(
                    gzip.compress(path.read_bytes(), mtime=0))
            elif path.suffix == ".command":
                target.write_text(path.read_text().rstrip() + "\n")
            else:
                shutil.copyfile(path, target)


if __name__ == "__main__":
    main()
