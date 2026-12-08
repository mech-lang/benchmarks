"""Keep the checked search in descending window coordinates."""

from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import run

root = Path("silesia-throughput")
stage = root / "descending-suffix"
compiler = root / "monotone-window-compiler"
artifact = root / "window-suffix-monotone/artifact"
library = Path("../compiler/libraries/mechdeflate")
pinned_source = (root / "window-suffix-monotone.mec").read_text()
assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
common = (library / "mechdeflate.mec").read_bytes()
allocation = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")

WALK = """// Rank zero is the oldest admitted distance in this search. Subtracting
// the next gap moves both read addresses without increasing the live distance.
#WindowSuffix(links<[u16]:1,98304>, input<[u8]>, prior-base<u64>, suffix-base<u64>, limit<u64>, key<u32>, tail-key<u32>, first<u64>, depth<u64>) => <u64>
  | :Read(rank<u64>, attempts<u64>)
  | :Choose(rank<u64>, attempts<u64>, prior<u64>, gap<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowSuffix(links, input, prior-base, suffix-base, limit, key, tail-key, first, depth) -> :Read(first, depth)
  :Read(rank, attempts)
    | rank > limit -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-add(prior-base, rank)
        at := bits/wrapping-add(suffix-base, rank)
        gap := level6-window-current(links, prior)
        ending := prefix-readable(input, at)
      } -> :Choose(rank, attempts, prior, gap, ending)
  :Choose(rank, attempts, prior, gap, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(bits/wrapping-sub(limit, rank), attempts))
    | attempts <= 1u64 || gap == 0u64 -> :Done(0u64)
    | * -> :Read(bits/wrapping-sub(rank, gap), bits/wrapping-sub(attempts, 1u64))
  :Done(word) => word.

"""

SEEK = """  :Seek(rank, attempts)
    | rank > limit -> :Done(0u64)
    | rank <= threshold -> :Read(rank, attempts)
    | attempts <= 1u64 -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-add(prior-base, rank)
        gap := level6-window-current(links, prior)
      } -> :Skip(rank, attempts, gap)
  :Skip(rank, attempts, gap)
    | gap == 0u64 -> :Done(0u64)
    | * -> :Seek(bits/wrapping-sub(rank, gap), bits/wrapping-sub(attempts, 1u64))
"""

def make_source(skip):
    walk = WALK
    if skip:
        walk = walk.replace("first<u64>, depth<u64>)", "first<u64>, depth<u64>, threshold<u64>)", 1)
        walk = walk.replace("  | :Read", "  | :Seek(rank<u64>, attempts<u64>)\n  | :Skip(rank<u64>, attempts<u64>, gap<u64>)\n  | :Read", 1)
        walk = walk.replace("first, depth) -> :Read(first, depth)\n", "first, depth, threshold) -> :Seek(first, depth)\n" + SEEK, 1)
        assert ":Seek(first, depth)" in walk
    helper = """level6-window-suffix(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  limit := bt-minimum(suffix-at, 32767u64)
  first := (distance == 0u64? | true => 32768u64 | false => distance)
  prior-base := bits/wrapping-sub(position, limit)
  suffix-base := suffix-at - limit
  rank := bits/wrapping-sub(limit, first)
  out := #WindowSuffix(links, input, prior-base, suffix-base, limit, key, tail-key, rank, attempts).

"""
    source = pinned_source
    if skip:
        helper = helper.replace("attempts<u64>)", "attempts<u64>, nearest<u64>)", 1)
        helper = helper.replace(
            "  out := #WindowSuffix(links, input, prior-base, suffix-base, limit, key, tail-key, rank, attempts).",
            """  threshold := bits/wrapping-sub(limit, nearest)
  out := (nearest > limit? | true => 0u64 | false => #WindowSuffix(links, input, prior-base, suffix-base, limit, key, tail-key, rank, attempts, threshold)).""",
        )
        source = source.replace(
            "  early := (at < through? | true => level6-window-current(links, at) >= 32768u64 | false => false)",
            """  nearest := (at < through? | true => level6-window-current(links, at) | false => 0u64)
  early := nearest >= 32768u64""",
            1,
        )
        source = source.replace("at, prefix-readable(input, at), distance, attempts)", "at, prefix-readable(input, at), distance, attempts, nearest)", 1)
        assert "nearest := (at < through?" in source
    start = source.index("#WindowSuffix(links<")
    finish = source.index("level6-window-prefix(links<", start)
    source = source[:start] + walk + source[finish:]
    start = source.index("level6-window-suffix(links<")
    finish = source.index("// Moving both sides", start)
    return source[:start] + helper + source[finish:]


for name, skip in (("descending", False), ("skip-nearer-prefixes", True)):
    out = stage / name
    out.mkdir()
    source = make_source(skip).encode()
    (out / "fragment.mec").write_bytes(source)
    encoder = out / "encoder.mec"
    encoder.write_bytes(assemble(common, source).replace(b"<[u8]>", b"<[u8]:1,_>"))
    copy2(artifact / "compiler.mcfg", out / "compiler.mcfg")
    with (out / "plan.log").open("w") as log:
        run([Path("quality-round/row-geometry/plan"), encoder, out / "program.mecb"],
            stdout=log, stderr=log, check=True)
    print("Prepared", name, flush=True)
    native = out / "native"
    with (out / "emit.log").open("w") as log:
        run(["python3", "-B", compiler / "emit.py", out, native, "--driver", compiler / "emit-monotone"],
            stdout=log, stderr=log, check=True)
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             "fixture-host.o", "fixture-mech.a", native / "program.o", allocation, "-o", out / "worker"],
            stdout=log, stderr=log, check=True)
    print("Linked", name, flush=True)
