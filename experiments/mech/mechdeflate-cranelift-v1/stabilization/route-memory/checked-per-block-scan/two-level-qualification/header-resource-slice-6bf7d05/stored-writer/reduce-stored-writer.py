"""Retain the frozen block writer inside its Level 6 literal-block transport."""
from pathlib import Path
import sys

compiler, output = map(Path, sys.argv[1:])
library = compiler / "libraries/mechdeflate"
shared = (library / "mechdeflate.mec").read_text()
level6 = (library / "level6.mec").read_text()

def section(source, start, end):
    return source[source.index("\n" + start) : source.index("\n" + end)]

# Retain the shared frozen helpers and bypass their public entry. The
# canonical lowering follows only the calls that this witness makes.
definitions, _ = shared.rsplit("\ndeflate-compress-into(input<[u8]>, output<[u8]>)", 1)
literal_bound = section(level6, "level6-sample-diversity(", "level6-compress-literals(")
outer = section(level6, "level6-compress-literals(", "level6-compress(")
outer = outer.replace(", tokens<[u64]>, fixed<[u32]>", "").replace(", tokens, fixed", "")
outer = outer.replace("  frequencies := optimal-count-packed-literals(input, begin, end - begin)\n", "")
old = "level6-flush-adaptive(bytes, bitbuf, bitcount, input, begin, end, tokens, frequencies, fixed, flag)"
assert outer.count(old) == 1
outer = outer.replace(old, "block-store-at(bytes, bitbuf, bitcount, input, begin, end, flag)")
output.write_text(definitions + literal_bound + outer + """
stored-writer-frontier(input<[u8]>, output<[u8]>) => (out<[u8]>) :=
  length := sequence/length(input)
  bytes := sequence/reserve(output, deflate-compress-bound(length))
  written := level6-compress-literals(input, bytes, 0u64, 0u64, 0u64, length)
  out := written.bytes.

stored-writer-frontier(input<[u8]>, output<[u8]>)
""")
