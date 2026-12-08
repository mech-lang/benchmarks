"""Fill four consecutive history entries with one pair of mutable rows."""
from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path

ROW = "<[u16]:1,98304>"

FILL = f"""level6-window-fill-tail(heads{ROW}, links{ROW}, input<[u8]>, position<u64>, stop<u64>) => (out<level6-window-rows>) :=
  more := position < stop
  next := (more?
    | true => level6-window-index-key(heads, links, position, bt-word32(prefix-readable(input, position)))
    | false => {{heads: heads, links: links}})
  out := (more?
    | true => level6-window-fill-tail(next.heads, next.links, input, bits/wrapping-add(position, 1u64), stop)
    | false => next).

level6-window-fill-group(heads{ROW}, links{ROW}, input<[u8]>, position<u64>, stop<u64>) => (out<level6-window-rows>) :=
  after := bits/wrapping-add(position, 4u64)
  more := after <= stop
  next := (more?
    | true => level6-window-index-group(heads, links, position, word-readable(input, position))
    | false => {{heads: heads, links: links}})
  out := (more?
    | true => level6-window-fill-group(next.heads, next.links, input, after, stop)
    | false => level6-window-fill-tail(next.heads, next.links, input, position, stop)).

"""


def group():
    result = [
        "// Four admitted positions stay inside this epoch and within both rings.",
        f"level6-window-index-group(heads{ROW}, links{ROW}, position<u64>, word<u64>) => (out<level6-window-rows>) :=",
        "  ~indexed := heads",
        "  ~distances := links",
        "  ordinal := bits/wrapping-add(32768u64, bits/and(position, 32767u64))",
        "  long-slot := level6-window-slot4(position)",
        "  short-slot := level6-window-slot3(position)",
    ]
    for i in range(4):
        key = "word" if i == 0 else f"bits/shift-right-wrap(word, {8*i}u64)"
        stamp = "ordinal" if i == 0 else f"bits/wrapping-add(ordinal, {i}u64)"
        long_at = "long-slot" if i == 0 else f"bits/wrapping-add(long-slot, {i}u64)"
        short_at = "short-slot" if i == 0 else f"bits/wrapping-add(short-slot, {i}u64)"
        result.extend([
            f"  key-{i} := {key}",
            f"  stamp-{i} := {stamp}",
            f"  long-{i} := level6-window-head4(key-{i})",
            f"  short-{i} := level6-window-head3(key-{i})",
            f"  old-long-{i} := bt-word16(indexed[long-{i}])",
            f"  old-short-{i} := bt-word16(indexed[short-{i}])",
            f"  indexed[long-{i}] = bt-narrow16(stamp-{i})",
            f"  indexed[short-{i}] = bt-narrow16(stamp-{i})",
            f"  distances[{long_at}] = bt-narrow16(bits/wrapping-sub(stamp-{i}, old-long-{i}))",
            f"  distances[{short_at}] = bt-narrow16(bits/wrapping-sub(stamp-{i}, old-short-{i}))",
        ])
    result.append("  out := {heads: indexed, links: distances}.\n\n")
    return "\n".join(result)


def transform(source, mode):
    begin = source.index("level6-window-index-group(")
    end = source.index("level6-window-fill-group(", begin)
    out = source if mode == "tail-only" else source[:begin] + group() + source[end:]
    if mode != "fused-group":
        begin = out.index("level6-window-fill-group(")
        end = out.index("level6-window-prepare(", begin)
        out = out[:begin] + FILL + out[end:]
    return out


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("fused-group", "separate-tail", "tail-only"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    compile_variant = run_path(str(stage / "compile-variant.py"))["compile_variant"]
    compile_variant(stage, args.mode, transform)
