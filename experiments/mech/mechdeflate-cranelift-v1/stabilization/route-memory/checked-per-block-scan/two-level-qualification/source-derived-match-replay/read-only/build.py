
from pathlib import Path
from hashlib import sha256
import shlex
import subprocess
import sys

base = Path(__file__).parent
frozen, output, compiler, config, limits = map(Path, sys.argv[1:])
output.mkdir()
source = frozen.read_text()
definitions, entry = source.rstrip().rsplit("\n", 1)
assert entry == "deflate-compress-level6-into(input<[u8]>, output<[u8]>)"

# Use the original match functions and keep the original miss and defer predicates.
full_seek = source.split("\nlevel6-window-seek-full(", 1)[1].split("\n\n", 1)[0]
ready_lazy = source.split("\nlevel6-reference-lazy-prepared(", 1)[1].split("\n\n", 1)[0]
miss = next(line for line in full_seek.splitlines() if line.startswith("  miss :="))
defer = next(line for line in ready_lazy.splitlines() if line.startswith("  defer :="))
wrap = r"""
<prepared-page-match> := <{position<u64> word<u64>}>

prepared-page-accept(input<[u8]>, links<[u16]:1,98304>, through<u64>, position<u64>, stop<u64>, length<u64>, distance<u64>) => (out<prepared-page-match>) :=
  more := position < stop
  next := (more? | true => level6-prepared-lookahead(input, links, through, position, length, distance) | false => 0u64)
  next-length := bits/shift-right-wrap(next, 16u64)
  next-distance := bits/and(next, 65535u64)
DEFER
  accepted := bits/or(bits/shift-left-wrap(length, 16u64), distance)
  out := (more?
    | true => (defer?
      | true => prepared-page-accept(input, links, through, position + 1u64, stop, next-length, next-distance)
      | false => {position: position, word: accepted})
    | false => {position: position, word: 0u64}).

prepared-page-seek(input<[u8]>, links<[u16]:1,98304>, through<u64>, position<u64>, stop<u64>, floor<u64>) => (out<prepared-page-match>) :=
  more := position < stop
  word := (more?
    | true => level6-window-find-full(links, through, input, position, floor, 35u64)
    | false => 0u64)
  distance := bits/and(word, 65535u64)
  width := bits/shift-right-wrap(word, 16u64)
MISS
  out := (miss?
    | true => prepared-page-seek(input, links, through, position + 1u64, stop, floor)
    | false => prepared-page-accept(input, links, through, position, stop, width, distance)).

prepared-page-next(input<[u8]>, links<[u16]:1,98304>, position<u64>, through<u64>, floor<u64>) => (out<prepared-page-match>) :=
  length := sequence/length(input)
  aligned := bits/and(through, 16383u64) == 0u64
  valid-page := through >= 49152u64 && through <= length
  first := bt-saturating-sub(through, 16384u64)
  stop := bt-saturating-sub(through, 258u64)
  current := position >= first && position < stop && floor < 65u64
  out := ((aligned && valid-page && current)?
    | true => prepared-page-seek(input, links, through, position, stop, floor)
    | false => {position: position, word: 0u64}).

prepared-page-next(input<[u8]>, links<[u16]:1,98304>, position<u64>, through<u64>, floor<u64>)
"""
source = output / "prepared.mec"
source.write_text(definitions + "\n" + wrap.replace("DEFER", defer).replace("MISS", miss))
args = [str(compiler), str(config), str(source), str(limits), str(output), "source"]
(output / "compile.command").write_text(shlex.join(args) + "\n")
with (output / "build.log").open("wb") as log:
    result = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT)
if result.returncode:
    print((output / "build.log").read_text()[-3500:])
    sys.exit(result.returncode)
print("frozen", sha256(frozen.read_bytes()).hexdigest())
print("kernel", sha256((output / "diagnostic.o").read_bytes()).hexdigest())
