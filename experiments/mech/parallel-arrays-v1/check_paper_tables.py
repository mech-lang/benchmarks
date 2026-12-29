"""Compare both checked-in CFAL transcriptions with the final journal PDF."""
import argparse
from collections import Counter
from decimal import Decimal
from pathlib import Path
import re
import subprocess

from draft16_suite import check
from paper_results import extract, read_paper, PROGRAMS, TARGETS
from portability import datasets

TARGET_KEYS = tuple(TARGETS.values())
# Column order of the printed summary tables. Appendix A uses another order.
TABLES = {
    5: ("nbody", ["1k", "10k", "100k"]),
    6: ("mg", ["A", "B", "C"]),
    7: ("quickhull", ["circle", "rectangle", "quadratic"]),
    8: ("attention", ["16384-64", "32768-64", "16384-128", "8192-128"]),
}


def parse_rows(text, columns):
    pattern = r"\b(Baseline|Accelerate|APL|DaCe|Futhark|SaC)[†‡§*]*" + (
        r"\s+(\d+(?:\.\d+)?|—)(?=\s|$)" * columns)
    for line in text.splitlines():
        match = re.search(pattern, line)
        if match:
            lang, *values = match.groups()
            yield lang.lower(), values


def compare(vector, row, column, value):
    expected = row[column]
    actual = "" if value in ("—", "–") else value
    label = f'{vector} {row["workload"]} {row["dataset"]} {column}'
    # Missing and rounded-to-zero cells have different meanings.
    check(bool(actual), bool(expected), label)
    if actual:
        check(Decimal(actual), Decimal(expected), label)


def summary(text, data):
    cells = 0
    for number, (workload, names) in TABLES.items():
        page, = [p for p in text.split("\f") if re.search(rf"\bTable {number}\b", p, re.M)]
        groups = 2 if number == 8 else 1
        width = len(names) // groups
        rows = list(parse_rows(page, width * 3))
        check([lang for lang, _ in rows], list(PROGRAMS) * groups, f"Table {number} rows")
        for i, (language, values) in enumerate(rows):
            for j, value in enumerate(values):
                name = names[(i // len(PROGRAMS))*width + j//3]
                row = data[workload, name]
                compare(f"Table {number}", row, language+"_"+TARGET_KEYS[j % 3], value)
                cells += 1
    return cells


def appendix_case(title, spec):
    if title == "𝑛-body":
        n, t = [10**int(e) for e in re.findall(r"= 10(\d+)", spec)]
        return "nbody", f"{n//1000}k", (n, t, None)
    if title == "FlashAttention":
        d, n = map(int, re.findall(r"\d+", spec))
        return "attention", f"{n}-{d}", (n, None, d)
    if title == "MG":
        n, t = {"A": (256, 4), "B": (256, 20), "C": (512, 20)}[spec]
        return "mg", spec, (n, t, None)
    return "quickhull", spec.lower(), (100_000_000, None, None)


def appendix(text, data):
    # Also check run counts, standard deviations, intervals, medians and
    # memory entries against the detailed archive, independently of Table 5-8.
    parsed = extract(text)
    if parsed != read_paper():
        raise ValueError("the detailed paper archive differs from the PDF")
    labels = r"^ *(𝑛-body|FlashAttention|Quickhull|MG), (1C|32C|GPU), (.+)$"
    headings = set()
    for title, target, spec in re.findall(labels, text, re.M):
        workload, name, dims = appendix_case(title, spec.strip())
        row = data[workload, name]
        check(tuple(int(row[k]) if row[k] else None for k in ("n", "steps", "d")), dims, name)
        check(row["unit"], "s" if workload == "quickhull" else "GFLOP/s", name)
        headings.add((workload, name, target))
    check(len(headings), len(data)*len(TARGETS), "Appendix A headers")
    return len(parsed)


def source_totals(text):
    """Table 9 groups the two DaCe targets in the MG row and omits their totals."""
    total, = re.findall(r"^ +Total Codebase +(.+)$", text, re.M)
    check(total.split(), ["399", "99", "—", "—", "448", "479", "2545", "5981"],
          "Table 9 SLOC totals")
    print("Table 9 source totals verified")


def dimensions(rows):
    return [tuple(r[k] for k in ("workload", "dataset", "unit", "n", "steps", "d")) for r in rows]


def verify(pdf):
    text = subprocess.check_output(["pdftotext", "-layout", pdf, "-"], encoding="utf-8")
    if "10.1016/j.jpdc.2026.105375" not in text:
        raise ValueError("expected the final JPDC article")
    check(dimensions(datasets()), dimensions(datasets(True)), "study dimensions and units")
    for detailed, fn in ((False, summary), (True, appendix)):
        rows = datasets(detailed)
        data = {(r["workload"], r["dataset"]): r for r in rows}
        check(len(data), 13, "unique inputs")
        check(len(rows), len(data), "input count")
        check(fn(text, data), len(data)*len(PROGRAMS)*len(TARGETS), "printed cell count")
        count = Counter(bool(row[k+"_"+t]) for row in rows for k in PROGRAMS for t in TARGET_KEYS)
        print(fn.__name__, count[True], "numbers and", count[False], "missing entries verified")
    source_totals(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    verify(parser.parse_args().pdf)
