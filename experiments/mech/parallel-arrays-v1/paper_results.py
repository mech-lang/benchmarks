"""Read Appendix A from the journal PDF converted with pdftotext -layout."""
import argparse
import csv
import re
from decimal import Decimal
from pathlib import Path

from portability import LANGUAGES, datasets, ratio
from run import ROOT

FULL = ROOT / "results/apple-m1-full"
PROGRAMS = ("baseline", *LANGUAGES)
TARGETS = {"1C": "1c", "32C": "cpu", "GPU": "gpu"}
NUMBERS = ("runs", "mean", "stddev", "ci_low", "ci_high", "median", "peak_mib")


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def extract(text):
    sections = re.split(r"(?m)^ *(?=(?:𝑛-body|FlashAttention|Quickhull|MG), (?:1C|32C|GPU),)",
                        text.split("A.1. 𝑁-body")[-1])[1:]
    result = {}
    for section in sections:
        lines = section.split("\n")
        kind, platform, label = lines[0].split(", ", 2)
        if kind == "𝑛-body":
            # The PDF text layer flattens powers of ten into e.g. 103.
            dataset = {"103": "1k", "104": "10k", "105": "100k"}[label.split()[2]]
        elif kind == "FlashAttention":
            dataset = "-".join(re.findall(r"\d+", label)[::-1])
        else:
            dataset = label if kind == "MG" else label.lower()
        for line in lines[1:12]:
            fields = line.lower().split()
            if not fields or fields[0] not in PROGRAMS:
                continue
            key = dataset, TARGETS[platform], fields[0]
            if key in result:
                raise ValueError(f"duplicate {key}")
            if fields[1:] == ["–"] * 5:
                numbers = [""] * len(NUMBERS)
            else:
                _, count, mean, pm, sd, low, high, median, memory = fields
                if pm != "±" or not low.startswith("[") or not low.endswith(",") or not high.endswith("]"):
                    raise ValueError(line)
                numbers = [count, mean, sd, low[1:-1], high[:-1], median, "" if memory == "–" else memory]
            result[key] = dict(zip(NUMBERS, numbers, strict=True))
    return validate(result)


def validate(records):
    """Match all cells including missing ones to the independent wide table."""
    rows = []
    for ds in datasets(True):
        for target in TARGETS.values():
            for program in PROGRAMS:
                key = ds["dataset"], target, program
                cell = records[key]
                if (cell["mean"] != ds[f"{program}_{target}"] or
                        any(bool(cell[k]) != bool(cell["mean"]) for k in NUMBERS[:-1])):
                    raise ValueError(f"unmatched appendix cell {key}")
                if cell["mean"]:
                    if (int(cell["runs"]) < 1 or Decimal(cell["ci_high"]) < Decimal(cell["ci_low"])
                            or any(not Decimal(s).is_finite() or Decimal(s) < 0 for s in cell.values() if s)):
                        raise ValueError(f"invalid appendix figures {key}")
                elif cell["peak_mib"]:
                    raise ValueError("unexpected memory")
                speed = ratio(ds, program, target)
                rows.append(dict(workload=ds["workload"], dataset=ds["dataset"], n=ds["n"],
                                 steps=ds["steps"], d=ds["d"], target=target, program=program,
                                 unit=ds["unit"], **cell,
                                 relative_to_baseline="" if speed is None else f"{speed:.9f}"))
    if len(rows) != len(records) or len(rows) != 234:
        raise ValueError("incomplete appendix")
    return rows


def read_paper(path=FULL / "paper.csv"):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    records = {(r["dataset"], r["target"], r["program"]): {k: r[k] for k in NUMBERS} for r in rows}
    if validate(records) != rows:
        raise ValueError("derived paper columns differ")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", type=Path)
    parser.add_argument("--output", type=Path, default=FULL / "paper.csv")
    args = parser.parse_args()
    write_csv(args.output, extract(args.text.read_text()))
