"""Keep the suffix walk's result in a private checked frame."""

from argparse import ArgumentParser
from pathlib import Path


RESULTS = {
    "scalar": ("", "word", ""),
    "nested": (
        "<level6-window-word> := <{word<u64>}>\n"
        "<level6-window-suffix-result> := <{result<level6-window-word>}>\n\n",
        "{result: {word: word}}",
        "result.word",
    ),
    "views": (
        "<level6-window-suffix-result> := <{links<[u16]:1,98304> input<[u8]> word<u64>}>\n\n",
        "{links: links, input: input, word: word}",
        "word",
    ),
}

FLAT = """level6-window-suffix-loop(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out@RESULT@) :=
  live := distance < 32768u64 && distance <= suffix-at
  prior := bits/wrapping-sub(position, distance)
  candidate := bits/wrapping-sub(suffix-at, distance)
  next := (live? | true => bits/wrapping-add(distance, level6-window-current(links, prior)) | false => 0u64)
  ending := (live? | true => load-prefix(input, candidate) | false => 0u32)
  matched := (live? | true => level6-window-compares-prefix(input, prior, key, tail-key, ending) | false => false)
  word := (matched? | true => level6-reference-found(distance, attempts) | false => 0u64)
  out := ((live && !matched && attempts > 1u64)?
    | true => level6-window-suffix-loop(links, input, position, key, suffix-at, tail-key, next, bits/wrapping-sub(attempts, 1u64))
    | false => @TERMINAL@).

"""

FUSED = """<level6-suffix-measure> := <{live<bool> matched<bool> next<u64>}>

level6-window-measure-suffix(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>) => (out<level6-suffix-measure>) :=
  prior := bits/wrapping-sub(position, distance)
  candidate := bits/wrapping-sub(suffix-at, distance)
  next := bits/wrapping-add(distance, level6-window-current(links, prior))
  ending := load-prefix(input, candidate)
  matched := level6-window-compares-prefix(input, prior, key, tail-key, ending)
  out := {live: true, matched: matched, next: next}.

level6-window-suffix-loop(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out@RESULT@) :=
  stopped := {live: false, matched: false, next: 0u64}
  measured := (distance >= 32768u64?
    | true => stopped
    | false => (distance > suffix-at?
      | true => stopped
      | false => level6-window-measure-suffix(links, input, position, key, suffix-at, tail-key, distance)))
  word := (measured.matched? | true => level6-reference-found(distance, attempts) | false => 0u64)
  out := ((measured.live && !measured.matched && attempts > 1u64)?
    | true => level6-window-suffix-loop(links, input, position, key, suffix-at, tail-key, measured.next, bits/wrapping-sub(attempts, 1u64))
    | false => @TERMINAL@).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def transform(source, mode, flat, fused_read):
    schema, terminal, selected = RESULTS[mode]
    start = source.index("#WindowSuffix(links<")
    end = source.index("level6-window-prefix(links<", start)
    if flat:
        result = "<u64>" if mode == "scalar" else "<level6-window-suffix-result>"
        walk = (FUSED if fused_read else FLAT).replace("@RESULT@", result).replace("@TERMINAL@", terminal)
        called = "level6-window-suffix-loop"
    else:
        walk = source[start:end]
        walk = once(walk, "=> <u64>\n", "=> <level6-window-suffix-result>\n")
        walk = once(walk, "  :Done(word) => word.", f"  :Done(word) => {terminal}.")
        called = "#WindowSuffix"
    source = source[:start] + schema + walk + source[end:]
    args = "(links, input, position, key, suffix-at, tail-key, first, attempts)"
    replacement = f"  selected := {called}{args}\n  out := selected.{selected}." if selected else f"  out := {called}{args}."
    return once(source, "  out := #WindowSuffix" + args + ".", replacement)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("mode", choices=tuple(RESULTS))
    cli.add_argument("--flat", action="store_true")
    cli.add_argument("--fused-read", action="store_true")
    args = cli.parse_args()
    if args.mode == "scalar" and not args.flat:
        cli.error("the scalar mode changes only the loop structure")
    if args.fused_read and not args.flat:
        cli.error("--fused-read requires --flat")
    text = transform(args.source.read_text(), args.mode, args.flat, args.fused_read)
    with args.output.open("x") as output:
        output.write(text)


if __name__ == "__main__":
    main()
