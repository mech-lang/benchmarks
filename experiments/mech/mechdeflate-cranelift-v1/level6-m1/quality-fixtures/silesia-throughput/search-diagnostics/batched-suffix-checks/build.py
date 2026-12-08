"""Build exact suffix walks that compare a group of saved candidates."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


def generate_suffix(width, storage, load_packet):
    generate_lanes = []
    for lane in range(width):
        distance = 'base' if lane == 0 else f'd{lane}'
        if lane:
            shift = 16 * (lane - 1)
            gap = f'bits/and(bits/shift-right-wrap(packet, {shift}u64), 65535u64)'
            generate_lanes.append(f'        {distance} := bits/wrapping-add(base, {gap})')
        generate_lanes.extend([
            f'        end{lane} := prefix-readable(input, bits/wrapping-sub(suffix-at, {distance}))',
            f'        hit{lane} := (end{lane} == tail-key? | true => {1 << lane}u64 | false => 0u64)',
        ])
    mask = 'hit0'
    for lane in range(1, width):
        mask = f'bits/or({mask}, hit{lane})'
    generate_lanes.append(f'        mask := {mask}')
    reads = '\n'.join(generate_lanes)
    last_shift = (width - 2) * 16
    after_shift = (width - 1) * 16
    return f"""// Compare the suffixes for a valid group before following its next record.
// Revisit the suffix hits in order and return the original remaining depth.
#WindowSuffix(links<[{storage}]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, limit<u64>, distance<u64>, attempts<u64>) => <u64>
  | :Read(base<u64>, depth<u64>)
  | :Group(base<u64>, depth<u64>, packet<u64>, last<u64>)
  | :Hits(base<u64>, depth<u64>, packet<u64>, mask<u64>)
  | :Check(base<u64>, depth<u64>, packet<u64>, mask<u64>, lane<u64>, distance<u64>, prior<u64>)
  | :Scalar(distance<u64>, depth<u64>)
  | :Single(distance<u64>, depth<u64>, prior<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowSuffix(links, input, position, key, suffix-at, tail-key, limit, distance, attempts) -> :Read(distance, attempts)
  :Read(base, depth)
    | base == 0u64 || base > limit -> :Done(0u64)
    | depth < {width}u64 -> :Scalar(base, depth)
    | * -> {{
        prior := bits/wrapping-sub(position, base)
        packet := {load_packet}(links, prior)
        last := bits/wrapping-add(base, bits/and(bits/shift-right-wrap(packet, {last_shift}u64), 65535u64))
      }} -> :Group(base, depth, packet, last)
  :Group(base, depth, packet, last)
    | last > limit || bits/and(packet, 65535u64) == 0u64 -> :Scalar(base, depth)
    | * -> {{
{reads}
      }} -> :Hits(base, depth, packet, mask)
  :Hits(base, depth, packet, mask)
    | mask == 0u64 -> {{
        next := bits/wrapping-add(base, bits/shift-right-wrap(packet, {after_shift}u64))
      }} -> :Read(next, bits/wrapping-sub(depth, {width}u64))
    | * -> {{
        lane := bits/trailing-zeros(mask)
        shift := bits/shift-left-wrap(bits/wrapping-sub(lane, 1u64), 4u64)
        gap := (lane != 0u64? | true => bits/and(bits/shift-right-wrap(packet, shift), 65535u64) | false => 0u64)
        chosen := bits/wrapping-add(base, gap)
        prior := bits/wrapping-sub(position, chosen)
      }} -> :Check(base, depth, packet, mask, lane, chosen, prior)
  :Check(base, depth, packet, mask, lane, distance, prior)
    | prefix-readable(input, prior) == key -> :Done(level6-reference-found(distance, bits/wrapping-sub(depth, lane)))
    | * -> :Hits(base, depth, packet, bits/and(mask, bits/wrapping-sub(mask, 1u64)))
  :Scalar(distance, depth)
    | distance == 0u64 || distance > limit || depth == 0u64 -> :Done(0u64)
    | * -> {{
        prior := bits/wrapping-sub(position, distance)
        ending := prefix-readable(input, bits/wrapping-sub(suffix-at, distance))
      }} -> :Single(distance, depth, prior, ending)
  :Single(distance, depth, prior, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, depth))
    | depth <= 1u64 -> :Done(0u64)
    | * -> {{
        next := level6-window-next(links, prior, distance)
      }} -> :Scalar(next, bits/wrapping-sub(depth, 1u64))
  :Done(word) => word.

"""


def transform(source, root, mode):
    if mode == 'pair':
        setup = run_path(str(root / 'prepare-window-bucket-pairs.py'))['transform']
        source = setup(source, scalar_walk=True)
        width, storage, load = 2, 'u32', 'level6-window-read-pair'
    else:
        setup = run_path(str(root / 'prepare-window-four-packets.py'))['transform']
        source = setup(source)
        width, storage, load = 4, 'u64', 'level6-window-link-packet'
    start = source.index('#WindowSuffix(links<')
    stop = source.index('level6-window-prefix(links<', start)
    source = source[:start] + generate_suffix(width, storage, load) + source[stop:]
    old = 'out := #WindowSuffix(links, input, position, key, suffix-at, tail-key, first, attempts).'
    assert source.count(old) == 1
    source = source.replace(old, 'limit := bt-minimum(position, 32767u64)\n  '
                            'out := #WindowSuffix(links, input, position, key, suffix-at, tail-key, limit, first, attempts).')
    return source


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("pair", "four"))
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
    fragment.write_text(transform(control.read_text(), root, args.mode))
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
