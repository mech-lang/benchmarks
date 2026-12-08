"""Store an exact fifth-byte rejection bit in Mech's existing halfword links."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import run


ENTRY = """// The low 15 bits count backwards from 32768. Zero represents
// an expired link, leaving the high bit available for the fifth byte.
level6-window-entry(links<[u16]:1,98304>, position<u64>) => (out<u64>) :=
  out := bt-word16(links[level6-window-slot4(position)]).

level6-window-entry-gap(entry<u64>) => (out<u64>) :=
  out := bits/wrapping-sub(32768u64, bits/and(entry, 32767u64)).

level6-window-current(links<[u16]:1,98304>, position<u64>) => (out<u64>) :=
  out := level6-window-entry-gap(level6-window-entry(links, position)).

"""


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def compact_gap(source):
    source = replace_once(source,
        "  distances[level6-window-slot4(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous4))",
        """  gap := bits/wrapping-sub(ordinal, previous4)
  live := bt-saturating-sub(32768u64, gap)
  fifth := bits/and(bits/shift-right-wrap(key, 17u64), 32768u64)
  distances[level6-window-slot4(position)] = bt-narrow16(bits/or(live, fifth))""")
    source = replace_once(source,
        "level6-window-index-key(heads, links, position, bt-word32(prefix-readable(input, position)))",
        """level6-window-index-key(heads, links, position, bits/or(bt-word32(prefix-readable(input, position)), bits/shift-left-wrap(byte-readable(input, bits/wrapping-add(position, 4u64)), 32u64)))""")
    start = source.index("level6-window-current(links<")
    stop = source.index("level6-window-next(links<", start)
    return source[:start] + ENTRY + source[stop:]


def use_tag(source):
    start = source.index("#WindowSuffix(links<")
    stop = source.index("level6-window-prefix(links<", start)
    loop = source[start:stop].replace("key<u32>, suffix-at", "key<u64>, suffix-at")
    loop = replace_once(loop,
        """        next := bits/wrapping-add(distance, level6-window-current(links, prior))
        candidate := bits/wrapping-sub(suffix-at, distance)
        ending := load-prefix(input, candidate)""",
        """        entry := level6-window-entry(links, prior)
        next := bits/wrapping-add(distance, level6-window-entry-gap(entry))
        candidate := bits/wrapping-sub(suffix-at, distance)
        tag := bits/and(bits/shift-right-wrap(key, 17u64), 32768u64)
        test := prior == 0u64 || bits/and(entry, 32768u64) == tag
        ending := (test? | true => load-prefix(input, candidate) | false => bt-narrow32(bits/xor(bt-word32(tail-key), 1u64)))""")
    loop = replace_once(loop, "level6-window-compares-prefix(input, prior, key, tail-key, ending)",
                        "level6-window-compares-prefix(input, prior, bt-narrow32(key), tail-key, ending)")
    source = source[:start] + loop + source[stop:]
    start = source.index("level6-window-suffix(links<")
    stop = source.index("level6-window-probe-live(", start)
    body = source[start:stop]
    assert body.count("position<u64>, key<u32>,") == 3
    body = body.replace("position<u64>, key<u32>,", "position<u64>, key<u64>,")
    body = replace_once(body, "level6-window-prefix(links, input, position, key, distance, attempts)",
                        "level6-window-prefix(links, input, position, bt-narrow32(key), distance, attempts)")
    body = replace_once(body, "attempts<u64>, previous<u64>, short-distance<u64>",
                        "attempts<u64>, entry<u64>, short-distance<u64>")
    body = replace_once(body, "  key := load-prefix(input, position)",
                        """  key := load-prefix(input, position)
  previous := level6-window-entry-gap(entry)
  tagged-key := bits/or(bt-word32(key), bits/shift-left-wrap(bits/and(entry, 32768u64), 17u64))""")
    body = replace_once(body, "level6-window-search(link-row, input, position, key, previous,",
                        "level6-window-search(link-row, input, position, tagged-key, previous,")
    body = replace_once(body, "  previous := level6-window-current(link-row, position)",
                        """  entry := level6-window-entry(link-row, position)
  previous := level6-window-entry-gap(entry)""")
    body = replace_once(body, "position, floor, maximum, nice, attempts, previous, short-distance,",
                        "position, floor, maximum, nice, attempts, entry, short-distance,")
    return source[:start] + body + source[stop:]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("gap-links", "tagged-links", "fused-literal-tails"))
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    current = json.loads((root / "latest-qualified.json").read_text())
    original = Path(current["source"])
    compiler = Path(current["compiler_driver"]).parent
    settings = Path(current["artifact"]) / "compiler.mcfg"
    source = original.read_text()
    if args.mode == "fused-literal-tails":
        transform = run_path(str(stage / "fuse-literal-tails.py"))["transform"]
        source = transform(source)
    else:
        source = compact_gap(source)
        if args.mode == "tagged-links":
            source = use_tag(source)
    output = stage / args.mode
    output.mkdir(exist_ok=True)
    fragment = output / "fragment.mec"
    fragment.write_text(source)
    library = lab.parent / "compiler/libraries/mechdeflate"
    assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
    encoder = output / "encoder.mec"
    encoder.write_bytes(assemble((library / "mechdeflate.mec").read_bytes(), fragment.read_bytes())
                        .replace(b"<[u8]>", b"<[u8]:1,_>"))
    copy2(settings, output / "compiler.mcfg")
    with (output / "plan.log").open("w") as log:
        run([lab / "quality-round/row-geometry/plan", encoder, output / "program.mecb"],
            cwd=lab, stdout=log, stderr=log, check=True)
    native = output / "native"
    with (output / "emit.log").open("w") as log:
        run(["python3", "-B", compiler / "emit.py", output, native, "--driver", Path(current["compiler_driver"])],
            cwd=lab, stdout=log, stderr=log, check=True)
    host = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = host / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    with (output / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator, "-o", output / "worker"],
            cwd=lab, stdout=log, stderr=log, check=True)
    (output / "inputs.json").write_text(json.dumps({
        "baseline_worker_sha256": sha256(Path(current["worker"]).read_bytes()).hexdigest(),
        "baseline_fragment_sha256": sha256(original.read_bytes()).hexdigest(),
        "compiler_driver_sha256": sha256(Path(current["compiler_driver"]).read_bytes()).hexdigest(),
        "compiler_settings_sha256": sha256(settings.read_bytes()).hexdigest(),
    }, indent=2) + "\n")
    print(output / "worker", flush=True)


if __name__ == "__main__":
    main()
