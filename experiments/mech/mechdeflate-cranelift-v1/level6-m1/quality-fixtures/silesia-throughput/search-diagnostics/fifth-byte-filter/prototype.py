"""Build and measure a one-bit fifth-byte absence proof during Level 6 refills."""

from argparse import ArgumentParser
from collections import Counter
from ctypes import addressof, c_uint8, c_uint16, c_uint32, create_string_buffer, memset
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import median
from subprocess import STDOUT, run
from time import perf_counter_ns


WINDOW = 32768
LONG = 2 * WINDOW
FILL = WINDOW // 2
LINK_BYTES = 2 * (LONG + WINDOW)
MASK_REPLICATION = (1 << 16) | (1 << 24)


def emit_refill(common):
    signature = "function u0:0(i64, i64, i64, i64, i64) apple_aarch64 {"
    header = "block0(v0: i64, v1: i64, v2: i64, v3: i64, v4: i64):"
    region = common["Region"](f"{signature}\n{header}\n}}")
    emit, add = region.emit, region.add
    base, heads, links, start, width = ("v0", "v1", "v2", "v3", "v4")
    short_heads = emit(f"iadd_imm.i64 {heads}, {4 * LONG}")
    short_links = emit(f"iadd_imm.i64 {links}, {2 * LONG}")
    flag_base = emit(f"iadd_imm.i64 {links}, {LINK_BYTES}")
    word_at = emit(f"iadd.i64 {base}, {start}")
    long_index = emit(f"band_imm.i64 {start}, {LONG - 1}")
    short_index = emit(f"band_imm.i64 {start}, {WINDOW - 1}")
    ordinal = emit(f"bor_imm.i64 {short_index}, {WINDOW}")
    long_index_bytes = emit(f"ishl_imm.i64 {long_index}, 1")
    short_index_bytes = emit(f"ishl_imm.i64 {short_index}, 1")
    flags_index = emit(f"ushr_imm.i64 {long_index}, 2")
    long_out = emit(f"iadd.i64 {links}, {long_index_bytes}")
    short_out = emit(f"iadd.i64 {short_links}, {short_index_bytes}")
    flags_out = emit(f"iadd.i64 {flag_base}, {flags_index}")
    multiplier = emit("iconst.i32 506832829")
    key_mask = emit("iconst.i32 0x00ff_ffff")
    multipliers = emit(f"splat.i32x4 {multiplier}")
    key_masks = emit(f"splat.i32x4 {key_mask}")
    one = emit("iconst.i32 1")
    zero = emit("iconst.i64 0")
    loop, done = region.block(), region.block()
    add(f"jump {loop}({zero}, {word_at}, {long_out}, {short_out}, {flags_out})")

    offset, cursor, long_out, short_out, flags_out = (region.value() for _ in range(5))
    region.begin(loop, (offset, cursor, long_out, short_out, flags_out))
    word = emit(f"load.i64 notrap little {cursor}")
    first = emit(f"iadd.i64 {ordinal}, {offset}")
    stamp = emit(f"ireduce.i32 {first}")
    folded = emit(f"ushr_imm.i64 {word}, 4")
    tag_bytes = emit(f"bxor.i64 {word}, {folded}")
    long_slots, short_slots = common["packed_slots"](region, word, multipliers, key_masks)
    flags = []
    for lane in range(4):
        hash4 = emit(f"extractlane {long_slots}, {lane}")
        hash3 = emit(f"extractlane {short_slots}, {lane}")
        hash4 = emit(f"uextend.i64 {hash4}")
        hash3 = emit(f"uextend.i64 {hash3}")
        long_offset = emit(f"ishl_imm.i64 {hash4}, 2")
        short_offset = emit(f"ishl_imm.i64 {hash3}, 1")
        long_head = emit(f"iadd.i64 {heads}, {long_offset}")
        short_head = emit(f"iadd.i64 {short_heads}, {short_offset}")
        here = emit(f"iadd_imm.i32 {stamp}, {lane}") if lane else stamp
        previous4 = emit(f"load.i32 notrap little {long_head}")
        previous3 = emit(f"load.i16 notrap little {short_head}")
        tag = emit(f"ushr_imm.i64 {tag_bytes}, {8 * (lane + 4)}")
        tag = emit(f"ireduce.i32 {tag}")
        tag = emit(f"band_imm.i32 {tag}, 7")
        bit = emit(f"ishl.i32 {one}, {tag}")
        epoch_mask = emit(f"imul_imm.i32 {bit}, {MASK_REPLICATION}")
        has_tag = emit(f"band.i32 {previous4}, {epoch_mask}")
        absent = emit(f"icmp_imm.i32 eq {has_tag}, 0")
        flag = emit(f"uextend.i32 {absent}")
        flags.append(emit(f"ishl_imm.i32 {flag}, {lane}") if lane else flag)
        mark = emit(f"ishl_imm.i32 {bit}, 16")
        previous_masks = emit(f"band_imm.i32 {previous4}, 0xffff_0000")
        masks = emit(f"bor.i32 {previous_masks}, {mark}")
        combined_head = emit(f"bor.i32 {masks}, {here}")
        here16 = emit(f"ireduce.i16 {here}")
        ordinal4 = emit(f"ireduce.i16 {previous4}")
        link4 = emit(f"isub.i16 {here16}, {ordinal4}")
        link3 = emit(f"isub.i16 {here16}, {previous3}")
        add(f"store.i32 notrap little {combined_head}, {long_head}")
        add(f"store.i16 notrap little {here16}, {short_head}")
        add(f"store.i16 notrap little {link4}, {long_out}+{lane * 2}")
        add(f"store.i16 notrap little {link3}, {short_out}+{lane * 2}")
    low = emit(f"bor.i32 {flags[0]}, {flags[1]}")
    high = emit(f"bor.i32 {flags[2]}, {flags[3]}")
    packet = emit(f"bor.i32 {low}, {high}")
    packet = emit(f"ireduce.i8 {packet}")
    add(f"store.i8 notrap little {packet}, {flags_out}")

    advance = emit(f"iadd_imm.i64 {offset}, 4")
    cursor = emit(f"iadd_imm.i64 {cursor}, 4")
    long_out = emit(f"iadd_imm.i64 {long_out}, 8")
    short_out = emit(f"iadd_imm.i64 {short_out}, 8")
    flags_out = emit(f"iadd_imm.i64 {flags_out}, 1")
    more = emit(f"icmp.i64 ult {advance}, {width}")
    add(f"brif {more}, {loop}({advance}, {cursor}, {long_out}, {short_out}, {flags_out}), {done}")
    region.begin(done)
    add("return")
    return f"{signature}\n{header}\n" + "\n".join(region.lines) + "\n}\n"


class FilterHeads:
    def __init__(self):
        self.raw = create_string_buffer(4 * LONG + 2 * WINDOW)
        self.address = addressof(self.raw)
        self.long = (c_uint32 * LONG).from_buffer(self.raw)
        self.short = (c_uint16 * WINDOW).from_buffer(self.raw, 4 * LONG)

    def clear(self):
        memset(self.address, 0, len(self.raw))

    def rebase(self):
        for index, head in enumerate(self.long):
            ordinal = max(0, (head & 65535) - WINDOW)
            bits = ((head >> 16) & 255) << 24
            self.long[index] = ordinal | bits
        for index, value in enumerate(self.short):
            self.short[index] = max(0, value - WINDOW)


class FilterLinks:
    def __init__(self):
        self.raw = create_string_buffer(LINK_BYTES + LONG // 4)
        self.address = addressof(self.raw)
        self.long = (c_uint16 * LONG).from_buffer(self.raw)
        self.flags = (c_uint8 * (LONG // 4)).from_buffer(self.raw, LINK_BYTES)

    def absent(self, position):
        slot = position & (LONG - 1)
        return (self.flags[slot // 4] >> (slot % 4)) & 1


def sample_windows(cases, input_bytes, control, filtered, rows):
    source = create_string_buffer(input_bytes)
    old_heads, old_links = rows(False), rows(False)
    new_heads, new_links = FilterHeads(), FilterLinks()
    most_recent = {}
    totals = Counter()
    for start, stop in cases:
        if start and start % WINDOW == 0:
            old_heads.rebase()
            new_heads.rebase()
        width = stop - start
        control(addressof(source), old_heads.address, old_links.address, start, width)
        filtered(addressof(source), new_heads.address, new_links.address, start, width)
        assert new_links.raw[:LINK_BYTES] == old_links.data
        assert all((head & 65535) == old for head, old in zip(new_heads.long, old_heads.long, strict=True))
        assert list(new_heads.short) == list(old_heads.short)
        for at in range(start, stop):
            prefix = input_bytes[at:at + 5]
            live = at - most_recent.get(prefix, -WINDOW) < WINDOW
            absent = new_links.absent(at)
            assert not (live and absent), at
            totals["positions"] += 1
            totals["absences"] += absent
            totals["absent_and_long_live"] += absent and new_links.long[at & (LONG - 1)] < WINDOW
            most_recent[prefix] = at
    return totals, new_links


def verify(control, filtered, rows):
    rng = Random(421260)
    size = WINDOW * 3 + FILL + 8
    pattern = b"ABCD!ABCD-ABCD0ABCDLABCDEF"
    payloads = {
        "random": rng.randbytes(size),
        "repeated": (pattern * ((size + len(pattern) - 1) // len(pattern)))[:size],
        "mixed": rng.randbytes(WINDOW) + bytes(FILL) + rng.randbytes(size - WINDOW - FILL),
    }
    spans = [(start, start + FILL) for start in range(0, size - 8, FILL)]
    return {name: sample_windows(spans, data, control, filtered, rows)[0] for name, data in payloads.items()}


def test_probes(name, source, control, filtered, rows, reference, count_visits):
    aggregate = Counter()
    for index in range(6):
        start = (len(source) // LONG - 2) * index // 5 * LONG
        data = source[start:start + LONG + 8]
        _, links = sample_windows([(at, at + FILL) for at in range(0, LONG, FILL)], data, control, filtered, rows)
        batch, expected, visits, _ = reference["queries"](data, links.long)
        aggregate["queries"] += len(expected)
        aggregate["visits"] += visits
        for query, result in enumerate(expected):
            at, gap, budget, _ = batch[query * 4:query * 4 + 4]
            if links.absent(at):
                assert result == 0, (name, start, at)
                aggregate["proved_absent"] += 1
                aggregate["avoided_visits"] += count_visits(links.long, at, gap, budget)
    return aggregate


def measure(source, control, filtered, rows):
    payload = create_string_buffer(source)
    actors = {"control": (control, rows(False), rows(False)), "filter": (filtered, FilterHeads(), FilterLinks())}
    starts = [(len(source) // FILL - 2) * index // 11 * FILL for index in range(12)]
    blocks = []
    for order in permutations(actors):
        for index, start in enumerate(starts):
            elapsed = {}
            for actor in order:
                worker, heads, links = actors[actor]
                heads.clear()
                if index == 0:
                    worker(addressof(payload), heads.address, links.address, start, FILL)
                    heads.clear()
                begin = perf_counter_ns()
                worker(addressof(payload), heads.address, links.address, start, FILL)
                elapsed[actor] = perf_counter_ns() - begin
            blocks.append({"position": start, "order": order, "positions": FILL, "ns": elapsed})
    return {"blocks": blocks, "ns_per_position": {
        actor: median(row["ns"][actor] / FILL for row in blocks) for actor in actors}}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    raw = root / "paired-history-refill"
    common = run_path(str(root / "guarded-history-fill/fuse-fill.py"))
    rows = run_path(str(raw / "prototype.py"))["Rows"]
    reference = run_path(str(raw / "probe.py"))
    count_visits = run_path(str(root / "predecessor-loads/coverage.py"))["count_visits"]
    loader = run_path(str(root / "linear-history-refill/check-refill.py"))["kernel_function"]
    emitter = root / "parser-spill-attribution/replay/target/release/mech-profiled-block-replay"
    out = args.output
    out.mkdir()
    source, native = out / "filter.clif", out / "native"
    source.write_text(emit_refill(common))
    with (out / "emit.log").open("w") as log:
        run([emitter, source, native, "lower-inspect"], check=True, stdout=log, stderr=STDOUT)
    control_dir = out / "control"
    control_dir.mkdir()
    control, control_pin = loader(control_dir, raw / "one-predecessor/native")
    filtered, filter_pin = loader(out, native)
    witness = verify(control, filtered, rows)
    counts, timings = {}, {}
    for name in ("mr", "x-ray", "mozilla", "webster", "ooffice"):
        data = (args.corpus / name).read_bytes()
        counts[name] = {"sha256": sha256(data).hexdigest(),
                        **test_probes(name, data, control, filtered, rows, reference, count_visits)}
        timings[name] = measure(data, control, filtered, rows)
    print(json.dumps({"code": {"control": control_pin, "filter": filter_pin},
                      "witness": witness, "probes": counts, "refill": timings}, indent=2))


if __name__ == "__main__":
    main()
