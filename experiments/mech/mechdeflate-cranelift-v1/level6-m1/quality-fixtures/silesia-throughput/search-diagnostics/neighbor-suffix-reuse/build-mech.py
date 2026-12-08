"""Carry a proved-live suffix from Mech's lazy admission into the first visit."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import run


ADMITTED_LOOKAHEAD = """// The caller has prepared this suffix and checked that its history is live.
level6-window-admitted-lookahead(links<[u16]:1,98304>, through<u64>, input<[u8]>, position<u64>, floor<u64>, maximum<u64>, attempts<u64>, at<u64>) => (out<u64>) :=
  previous := level6-window-current(links, position)
  nice := bt-minimum(maximum, 65u64)
  admitted := previous < 32768u64 && floor < nice
  key := (admitted? | true => prefix-readable(input, position) | false => 0u32)
  found := (admitted?
    | true => level6-window-suffix(links, input, position, key, at, prefix-readable(input, at), previous, attempts)
    | false => 0u64)
  out := (found != 0u64?
    | true => level6-window-resume-lookahead(links, through, input, position, key, floor, maximum, nice, found)
    | false => bits/shift-left-wrap(floor, 16u64)).

level6-window-resume-lookahead(links<[u16]:1,98304>, through<u64>, input<[u8]>, position<u64>, key<u32>, floor<u64>, maximum<u64>, nice<u64>, found<u64>) => (out<u64>) :=
  selected := bits/and(found, 65535u64)
  remaining := bits/shift-right-wrap(found, 16u64)
  prior := bits/wrapping-sub(position, selected)
  width := extend-length(input, position, prior, 4u64, maximum)
  improved := width > floor
  best := (improved? | true => width | false => floor)
  chosen := (improved? | true => selected | false => 0u64)
  next := (best < nice && remaining > 1u64? | true => level6-window-next(links, prior, selected) | false => 0u64)
  out := (next != 0u64?
    | true => level6-window-search(links, input, position, key, next, bits/wrapping-sub(remaining, 1u64), best, chosen, maximum, nice, through)
    | false => bits/or(bits/shift-left-wrap(best, 16u64), chosen)).

"""


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def transform(source):
    marker = "level6-window-probe-live("
    start = source.index(marker)
    stop = source.index("// The split counters", start)
    probe = source[start:stop]
    probe = replace_once(probe,
        "maximum<u64>, attempts<u64>) => (out<level6-search-result>)",
        "maximum<u64>, attempts<u64>, admitted-at<u64>) => (out<level6-search-result>)")
    probe = replace_once(probe,
        "  found := level6-window-find(link-row, indexed-through, input, position, floor, maximum, attempts)",
        """  found := (admitted-at != 0u64?
    | true => level6-window-admitted-lookahead(link-row, indexed-through, input, position, floor, maximum, attempts, admitted-at)
    | false => level6-window-find(link-row, indexed-through, input, position, floor, maximum, attempts))""")
    probe = replace_once(probe,
        "input-length<u64>, floor<u64>, attempts<u64>) => (out<level6-search-result>)",
        "input-length<u64>, floor<u64>, attempts<u64>, admitted-at<u64>) => (out<level6-search-result>)")
    probe = replace_once(probe, "input, position, floor, maximum, attempts)\n    | false",
                         "input, position, floor, maximum, attempts, admitted-at)\n    | false")
    source = source[:start] + ADMITTED_LOOKAHEAD + probe + source[stop:]

    start = source.index("level6-lookahead-suffix-gap(")
    stop = source.index("// Bring the leading-zero", start)
    source = source[:start] + source[stop:]
    source = replace_once(source,
        "  gap := level6-lookahead-suffix-gap(link-row, indexed-through, position, length, look)",
        """  suffix := bits/wrapping-add(position, bt-saturating-sub(length, 3u64))
  prepared := look && length >= 4u64 && suffix < indexed-through
  gap := (prepared? | true => level6-window-current(link-row, suffix) | false => 0u64)""")
    source = replace_once(source,
        """  next := (possible?
    | true => level6-reference-probe(head-row, link-row, indexed-through, input, position + 1u64, input-length, floor, 17u64)""",
        """  admitted-at := ((prepared && floor >= 4u64 && (floor == (length - 1u64)))? | true => suffix | false => 0u64)
  next := (possible?
    | true => level6-reference-probe(head-row, link-row, indexed-through, input, position + 1u64, input-length, floor, 17u64, admitted-at)""")
    return source


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", nargs="?", default="admitted-lookahead", choices=("admitted-lookahead", "fused-single-literal"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    output = stage / args.mode
    output.mkdir(exist_ok=True)
    old = root / "window-suffix-monotone.mec"
    fragment = output / "fragment.mec"
    prepare = transform if args.mode == "admitted-lookahead" else run_path(
        str(stage / "fuse-single-literal.py")
    )["transform"]
    fragment.write_text(prepare(old.read_text()))
    library = lab.parent / "compiler/libraries/mechdeflate"
    assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
    encoder = output / "encoder.mec"
    encoder.write_bytes(assemble((library / "mechdeflate.mec").read_bytes(), fragment.read_bytes())
                        .replace(b"<[u8]>", b"<[u8]:1,_>"))
    copy2(root / "window-suffix-monotone/artifact/compiler.mcfg", output / "compiler.mcfg")
    with (output / "plan.log").open("w") as log:
        run([lab / "quality-round/row-geometry/plan", encoder, output / "program.mecb"],
            cwd=lab, stdout=log, stderr=log, check=True)
    compiler = root / "monotone-window-compiler"
    native = output / "native"
    with (output / "emit.log").open("w") as log:
        run(["python3", "-B", compiler / "emit.py", output, native, "--driver", compiler / "emit-monotone"],
            cwd=lab, stdout=log, stderr=log, check=True)
    host = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = host / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    with (output / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator, "-o", output / "worker"],
            cwd=lab, stdout=log, stderr=log, check=True)
    print(output / "worker", flush=True)


if __name__ == "__main__":
    main()
