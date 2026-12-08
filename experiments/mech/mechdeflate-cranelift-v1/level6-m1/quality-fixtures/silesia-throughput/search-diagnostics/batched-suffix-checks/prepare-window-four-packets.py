"""Store four predecessor distances together and visit them in original order."""

from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path


INDEX = f"""// A word holds the four newest positions for its bucket. Each lane
// is at most the current ordinal, so subtraction cannot borrow between lanes.
level6-window-index-key(heads<[u64]:1,98304>, links<[u64]:1,98304>, position<u64>, key<u64>) => (out<level6-window-rows>) :=
  head4 := level6-window-head4(key)
  head3 := level6-window-head3(key)
  ordinal := bits/wrapping-add(32768u64, bits/and(position, 32767u64))
  previous4 := heads[head4]
  previous3 := heads[head3]
  ~indexed := heads
  indexed[head4] = bits/or(bits/shift-left-wrap(previous4, 16u64), ordinal)
  indexed[head3] = ordinal
  ~distances := links
  repeated := bits/wrapping-mul(ordinal, {0x0001000100010001}u64)
  distances[level6-window-slot4(position)] = bits/wrapping-sub(repeated, previous4)
  distances[level6-window-slot3(position)] = bits/wrapping-sub(ordinal, previous3)
  out := {{heads: indexed, links: distances}}.

// Subtract the epoch in each live lane and clear older entries.
level6-window-rebase-packet(word<u64>) => (out<u64>) :=
  marks := bits/and(word, {0x8000800080008000}u64)
  keep := bits/wrapping-sub(marks, bits/shift-right-wrap(marks, 15u64))
  out := bits/and(word, keep).

"""


def suffix_loop():
    names = ("First", "Second", "Third", "Fourth")
    states = []
    for lane, name in enumerate(names):
        position = "base<u64>, attempts<u64>" if lane == 0 else "base<u64>, distance<u64>, attempts<u64>, packet<u64>"
        states.append(f"  | :Read{name}({position})")
        states.append(f"  | :Choose{name}(base<u64>, distance<u64>, attempts<u64>, packet<u64>, prior<u64>, ending<u32>)")
    lines = [
        "// An in-window predecessor packet preserves the visit count and order.",
        "#WindowSuffix(links<[u64]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => <u64>",
        *states,
        "  | :Done(word<u64>).",
        "#WindowSuffix(links, input, position, key, suffix-at, tail-key, distance, attempts) -> :ReadFirst(distance, attempts)",
    ]
    for lane, name in enumerate(names):
        distance = "base" if lane == 0 else "distance"
        receiver = "base, attempts" if lane == 0 else "base, distance, attempts, packet"
        lines.extend([
            f"  :Read{name}({receiver})",
            f"    | {distance} >= 32768u64 -> :Done(0u64)",
            "    | * -> {",
            f"        prior := bits/wrapping-sub(position, {distance})",
        ])
        if lane == 0:
            lines.append("        packet := level6-window-link-packet(links, prior)")
        lines.extend([
            f"        ending := prefix-readable(input, bits/wrapping-sub(suffix-at, {distance}))",
            f"      }} -> :Choose{name}(base, {distance}, attempts, packet, prior, ending)",
            f"  :Choose{name}(base, distance, attempts, packet, prior, ending)",
            "    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, attempts))",
            "    | attempts <= 1u64 -> :Done(0u64)",
            "    | * -> {",
        ])
        payload = "packet" if lane == 0 else f"bits/shift-right-wrap(packet, {lane * 16}u64)"
        delta = payload if lane == 3 else f"bits/and({payload}, 65535u64)"
        args = "next, bits/wrapping-sub(attempts, 1u64)" if lane == 3 else "base, next, bits/wrapping-sub(attempts, 1u64), packet"
        receiver_name = names[(lane + 1) % len(names)]
        lines.extend([
            f"        next := bits/wrapping-add(base, {delta})",
            f"      }} -> :Read{receiver_name}({args})",
        ])
    lines.extend(["  :Done(word) => word.", "", ""])
    return "\n".join(lines)


def transform(source):
    once = run_path(str(Path(__file__).with_name("prepare-window-bucket-pairs.py")))["once"]
    source = source.replace("<[u16]:1,98304>", "<[u64]:1,98304>")
    source = once(source, "out := [0u16 | i <- 0u64..=98303u64].",
                  "out := [0u64 | i <- 0u64..=98303u64].")
    source = once(source, "true => 32768u16 | false => 0u16",
                  "true => 32768u64 | false => 0u64")
    begin = source.index("level6-window-index-key(heads<")
    end = source.index("level6-window-index-group(heads<", begin)
    source = source[:begin] + INDEX + source[end:]
    source = once(source, "true => rebase-node(head-row)", "true => level6-window-rebase-packet(head-row)")
    source = once(
        source,
        """level6-window-current(links<[u64]:1,98304>, position<u64>) => (out<u64>) :=
  out := bt-word16(links[level6-window-slot4(position)]).""",
        """level6-window-link-packet(links<[u64]:1,98304>, position<u64>) => (out<u64>) :=
  out := links[level6-window-slot4(position)].

level6-window-current(links<[u64]:1,98304>, position<u64>) => (out<u64>) :=
  out := bits/and(level6-window-link-packet(links, position), 65535u64).""",
    )
    source = once(source, "bt-word16(link-row[level6-window-slot3(position)])",
                  "link-row[level6-window-slot3(position)]")
    begin = source.index("#WindowSuffix(links<")
    end = source.index("level6-window-prefix(links<", begin)
    return source[:begin] + suffix_loop() + source[end:]


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as dest:
        dest.write(transform(args.input.read_text()))
