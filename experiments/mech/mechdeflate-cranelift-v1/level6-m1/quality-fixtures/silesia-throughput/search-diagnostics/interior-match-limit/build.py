"""Specialize only scan ranges with a complete maximum-length window."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


EXTEND = """// The full window is admitted by the caller. The final word covers
// offsets 250 through 257, including two bytes already compared.
level6-window-extend-full(input<[u8]>, position<u64>, prior<u64>, length<u64>) => (out<u64>) :=
  at := (length <= 250u64? | true => length | false => 250u64)
  left := word-readable(input, bits/wrapping-add(position, at))
  right := word-readable(input, bits/wrapping-add(prior, at))
  difference := bits/xor(left, right)
  out := (difference != 0u64?
    | true => bits/wrapping-add(at, bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64))
    | false => (length <= 250u64?
      | true => level6-window-extend-full(input, position, prior, bits/wrapping-add(length, 8u64))
      | false => 258u64)).

"""


WRAPPER = """// The stop is exclusive. Every seek position in a full range has
// at least 258 readable bytes even at the last position before stop.
level6-window-seek(input<[u8]>, links<[u16]:1,98304>, through<u64>, freqs<[u32]>, position<u64>, stop<u64>, input-length<u64>, floor<u64>) => (out<level6-literal-run>) :=
  full := input-length >= 258u64 && stop <= bt-saturating-sub(input-length, 257u64)
  out := (full?
    | true => level6-window-seek-full(input, links, through, freqs, position, stop, floor)
    | false => level6-window-seek-tail(input, links, through, freqs, position, stop, input-length, floor)).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def full_find(source):
    start = source.index("level6-window-search(links<")
    end = source.index("level6-window-probe-live(head-row<", start)
    section = source[start:end]
    section = section.replace('level6-window-search(', 'level6-window-search-full(')
    section = section.replace('level6-window-find-key(', 'level6-window-find-key-full(')
    section = section.replace('level6-window-find(', 'level6-window-find-full(')
    section = once(section, ', maximum<u64>, nice<u64>, through<u64>', ', through<u64>')
    section = once(section, 'result, chosen, maximum, nice, through', 'result, chosen, through')
    section = once(section, 'result < nice && remaining > 1u64', 'result < 65u64 && remaining > 1u64')
    section = once(section, """  width := (remaining != 0u64? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)""",
                    """  width := (remaining != 0u64?
    | true => (selected <= position?
      | true => level6-window-extend-full(input, position, prior, 4u64)
      | false => extend-length(input, position, prior, 4u64, 258u64))
    | false => best)""")
    section = once(section, ', floor<u64>, maximum<u64>, nice<u64>, attempts<u64>', ', floor<u64>, attempts<u64>')
    section = once(section, '  key := load-prefix(input, position)', '  key := prefix-readable(input, position)')
    section = once(section, 'best, short, maximum, nice, indexed-through', 'best, short, indexed-through')
    section = once(section, ', floor<u64>, maximum<u64>, attempts<u64>', ', floor<u64>, attempts<u64>')
    section = once(section, '  nice := bt-minimum(maximum, 65u64)\n', '')
    section = once(section, '(floor < nice)', '(floor < 65u64)')
    section = once(section, 'position, floor, maximum, nice, attempts', 'position, floor, attempts')
    return EXTEND + section


def dispatch_block(source):
    start = source.index('level6-reference-scan(input<')
    end = source.index('level6-reference-block(input<', start)
    scan = source[start:end]
    tail = scan.replace('level6-reference-scan(', 'level6-reference-scan-tail(')
    tail = once(tail, 'level6-window-seek(', 'level6-window-seek-tail(')
    full = scan.replace('level6-reference-scan(', 'level6-reference-scan-full(')
    full = once(full, 'level6-window-seek(', 'level6-window-seek-full(')
    full = once(full, 'freqs, position, limit, input-length, floor - 1u64)',
                'freqs, position, limit, floor - 1u64)')
    signature = scan.splitlines()[0]
    choose = signature + """
  full := input-length >= 258u64 && limit <= bt-saturating-sub(input-length, 257u64)
  out := (full?
    | true => level6-reference-scan-full(input, head-row, link-row, indexed-through, tokens, freqs, observations, position, begin, limit, input-length, floor)
    | false => level6-reference-scan-tail(input, head-row, link-row, indexed-through, tokens, freqs, observations, position, begin, limit, input-length, floor)).

"""
    return source[:start] + tail + full + choose + source[end:]


def transform(source, mode):
    begin = source.index('level6-window-seek(input<')
    end = source.index('// With only literals', begin)
    seek = source[begin:end]
    tail = seek.replace('level6-window-seek(', 'level6-window-seek-tail(')
    interior = seek.replace('level6-window-seek(', 'level6-window-seek-full(')
    interior = once(interior, 'stop<u64>, input-length<u64>, floor<u64>', 'stop<u64>, floor<u64>')
    interior = once(interior, '  maximum := bt-minimum(bits/wrapping-sub(input-length, position), 258u64)\n', '')
    interior = once(interior, '((more && maximum >= 5u64)?', '(more?')
    interior = once(interior, 'stop, input-length, floor)', 'stop, floor)')
    if mode == 'window':
        finder = full_find(source)
        interior = once(interior, 'level6-window-find(links, through, input, position, floor, maximum, 35u64)',
                        'level6-window-find-full(links, through, input, position, floor, 35u64)')
    else:
        finder = ''
        interior = once(interior, 'position, floor, maximum, 35u64)', 'position, floor, 258u64, 35u64)')
    if mode == 'block':
        return dispatch_block(source[:begin] + tail + interior + source[end:])
    return source[:begin] + finder + tail + interior + WRAPPER + source[end:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("range", "window", "block"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    current = json.loads((stage / "starting-qualification.json").read_text())
    control = Path(current["source"])
    driver = Path(current["compiler_driver"])
    settings = Path(current["artifact"]) / "compiler.mcfg"
    out = stage / args.mode
    out.mkdir()
    fragment = out / "fragment.mec"
    fragment.write_text(transform(control.read_text(), args.mode))
    library = lab.parent / "compiler/libraries/mechdeflate"
    assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
    encoder = out / "encoder.mec"
    encoder.write_bytes(assemble((library / "mechdeflate.mec").read_bytes(), fragment.read_bytes())
                        .replace(b"<[u8]>", b"<[u8]:1,_>"))
    copy2(settings, out / "compiler.mcfg")
    with (out / "plan.log").open("w") as log:
        run([lab / "quality-round/row-geometry/plan", encoder, out / "program.mecb"],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    native = out / "native"
    with (out / "emit.log").open("w") as log:
        run(["python3", "-B", driver.parent / "emit.py", out, native, "--driver", driver],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    allocator_home = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = allocator_home / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator,
             "-o", out / "worker"], cwd=lab, stdout=log, stderr=STDOUT, check=True)
    pins = {key: sha256(path.read_bytes()).hexdigest() for key, path in {
        "source": fragment, "source_control": control, "driver": driver, "settings": settings,
        "canonical": out / "program.mecb", "program": native / "program.o", "worker": out / "worker",
        "control": Path(current["worker"]) }.items()}
    (out / "build-pins.json").write_text(json.dumps(pins, indent=2) + "\n")
    print(out / "worker", flush=True)


if __name__ == "__main__":
    main()
