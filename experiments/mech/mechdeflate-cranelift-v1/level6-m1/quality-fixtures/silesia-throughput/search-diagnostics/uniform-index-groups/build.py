"""Use a single table read and update for four equal consecutive keys."""
from pathlib import Path
from runpy import run_path

HELPER = """// A group lies entirely inside one fill and one window epoch.
level6-window-index-uniform(heads<[u16]:1,98304>, links<[u16]:1,98304>, position<u64>, word<u64>) => (out<level6-window-rows>) :=
  head4 := level6-window-head4(word)
  head3 := level6-window-head3(word)
  first := bits/wrapping-add(32768u64, bits/and(position, 32767u64))
  last := bt-narrow16(bits/wrapping-add(first, 3u64))
  previous4 := bt-word16(heads[head4])
  previous3 := bt-word16(heads[head3])
  ~indexed := heads
  indexed[head4] = last
  indexed[head3] = last
  link4 := level6-window-slot4(position)
  link3 := level6-window-slot3(position)
  ~distances := links
  distances[link4] = bt-narrow16(bits/wrapping-sub(first, previous4))
  distances[link4 + 1u64] = 1u16
  distances[link4 + 2u64] = 1u16
  distances[link4 + 3u64] = 1u16
  distances[link3] = bt-narrow16(bits/wrapping-sub(first, previous3))
  distances[link3 + 1u64] = 1u16
  distances[link3 + 2u64] = 1u16
  distances[link3 + 3u64] = 1u16
  out := {heads: indexed, links: distances}.

// Seven equal bytes give four equal keys of either width.
level6-window-index-group(heads<[u16]:1,98304>, links<[u16]:1,98304>, position<u64>, word<u64>) => (out<level6-window-rows>) :=
  shifted := bits/shift-right-wrap(word, 8u64)
  uniform := bits/and(bits/xor(word, shifted), 281474976710655u64) == 0u64
  out := (uniform?
    | true => level6-window-index-uniform(heads, links, position, word)
    | false => level6-window-index-distinct(heads, links, position, word)).

"""

def transform(source, _):
    start = source.index("level6-window-index-group(")
    stop = source.index("level6-window-fill-group(", start)
    ordinary = source[start:stop].replace("level6-window-index-group(", "level6-window-index-distinct(", 1)
    return source[:start] + ordinary + HELPER + source[stop:]

if __name__ == "__main__":
    p = Path(__file__).resolve().parent
    emit = run_path(str(p / "compile-variant.py"))["compile_variant"]
    emit(p, "uniform-seven", transform)
