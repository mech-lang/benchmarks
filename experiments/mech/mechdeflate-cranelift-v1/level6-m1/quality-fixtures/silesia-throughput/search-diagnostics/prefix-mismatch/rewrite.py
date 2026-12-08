"""Reorder first-word candidate checks in the frozen Cranelift parser."""

from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from struct import pack_into, unpack_from
from subprocess import check_output


PARSER = "_mech_guarded_history_fill_parser"
B = 0x14000000
B_HS = 0x54000002
B_LO = 0x54000003
NOP = 0xD503201F


@dataclass(frozen=True)
class Probe:
    start: int
    miss: int
    base: int
    data: int
    key: int
    difference: int
    width: int
    budget: int
    partial: int
    expired: int
    rejected: int
    found: int


INITIAL = Probe(13060, 13424, 21, 4, 2, 5, 25, 1, 119040, 13440, 39336, 16620)
LAZY = Probe(17976, 18340, 20, 6, 5, 7, 3, 2, 119060, 18812, 21680, 18816)


def digest(data):
    return sha256(data).hexdigest()


def check_probe(spec, code):
    a = code.address
    start, miss = spec.start, spec.miss
    base, data, key, difference, width, budget = (
        f"x{reg}" for reg in (spec.base, spec.data, spec.key, spec.difference, spec.width, spec.budget)
    )
    code.expect(start,
                f"ldr {data}, [{base}, x26]", "and x27, x26, #0xffff", f"eor {difference}, {data}, {key}",
                "ldrh w27, [x16, x27, lsl #1]", "sub x27, x26, x27", f"mov {data}, #0x8",
                f"cbz {difference}, {a(start - 20)}", f"bic x22, {difference}, x23",
                f"cbnz x22, {a(miss)}", f"rbit x22, {difference}", "clz x22, x22", f"lsr {width}, x22, #3",
                f"b {a(spec.partial)}")
    code.expect(miss, f"subs {budget}, {budget}, #0x1", f"b.ls {a(spec.expired)}", "cmp x27, x0",
                f"b.hs {a(start - 4)}")
    for at in range(start + 4, start + 52, 4):
        assert code.parents[at] == {at - 4}, (at, code.parents[at])
    assert code.parents[miss] == {start + 32}
    for at in range(miss + 4, miss + 16, 4):
        assert code.parents[at] == {at - 4}, (at, code.parents[at])


def test_prefix_first(spec, words, code):
    check_probe(spec, code)
    at = spec.start
    # A zero full word has zero masked bits. Check the full word only
    # on a candidate that passed the original prefix comparison.
    return {at + 24: words[at + 28],
            at + 28: code.relocate(words, at + 32, at + 28),
            at + 32: code.relocate(words, at + 24, at + 32)}, {
                "prefix_check": at + 24, "full_word_check": at + 32,
            }


def fall_through_on_rejection(spec, words, code):
    check_probe(spec, code)
    at, hit, branch = spec.start, spec.miss, code.branch
    a = code.address
    initial = spec == INITIAL
    if initial:
        code.expect(hit + 16, f"cbnz x3, {a(spec.found)}", f"b {a(spec.rejected)}")
        assert code.parents[hit + 16] == {hit + 4, hit + 12}
    else:
        code.expect(hit + 16, f"cbz x4, {a(spec.rejected)}", f"b {a(spec.found)}")
        code.expect(spec.expired, f"cbz x4, {a(spec.rejected)}")
        assert spec.expired + 4 == spec.found
        assert code.parents[hit + 16] == {hit + 12}

    # The unsigned branch still consumes a visit and advances only
    # when the old budget exceeded one and the same link is eligible.
    flags = code.live["NZCV"]
    checked = {target: code.dead(target, flags) for target in
               (at - 4, spec.expired if not initial else spec.found, spec.rejected)}
    patch = {
        at + 24: words[at + 28],
        at + 28: branch(words[at + 32] ^ 0x01000000, at + 28, hit),
        at + 32: words[hit],
        at + 36: 0xFA408360,  # ccmp x27, x0, #0, hi
        at + 40: branch(B_HS, at + 40, at - 4),
        hit: code.relocate(words, at + 24, hit),
        hit + 4: words[at + 36],
        hit + 8: words[at + 40],
        hit + 12: words[at + 44],
        hit + 16: code.relocate(words, at + 48, hit + 16),
    }
    if initial:
        patch[at + 44] = code.relocate(words, hit + 16, at + 44)
        patch[at + 48] = code.relocate(words, hit + 20, at + 48)
    else:
        patch[at + 44] = branch(B, at + 44, spec.expired)
        patch[at + 48] = NOP
    return patch, {"mismatch_fallthrough": at + 32, "matched_word": hit, "dead_flag_paths": checked}


def read_suffix_before_boundary(words, code):
    patch, checked = {}, {}
    a = code.address
    for start, width, position, copy, ready, miss in (
        (12956, 25, 24, 2, 12996, 39336),
        (17872, 3, 28, 5, 17912, 18812),
        (118888, 25, 24, 2, 12996, 16620),
    ):
        code.expect(start, f"sub x22, x{width}, #0x3", f"add x23, x{position}, x22",
                    "ldr x8, [sp, #0x2d8]", "cmp x23, x8", f"b.hs {a(ready)}",
                    "and x27, x23, #0xffff", f"mov x{copy}, x16",
                    "ldrh w27, [x16, x27, lsl #1]", "cmp x27, #0x8, lsl #12",
                    f"b.hs {a(miss)}")
        for at in range(start + 4, start + 40, 4):
            assert code.parents[at] == {at - 4}, (at, code.parents[at])
        flags = code.live["NZCV"]
        preserve_copy = copy == 5
        retired = (27, flags) if preserve_copy else (copy, 27, flags)
        miss_retired = (flags,) if preserve_copy else (copy, flags)
        base_definition = 17844 if preserve_copy else 39160
        assert code.reaching_definitions(start, 16) == {base_definition}
        code.expect(base_definition, "ldr x16, [sp, #0x380]")
        checked[start] = {"ready_dead_paths": code.dead(ready, *retired),
                          "miss_dead_paths": code.dead(miss, *miss_retired),
                          "link_base_definition": base_definition,
                          "conditional_link_copy": preserve_copy}
        # The mask still bounds the halfword to the long row allocated
        # for the entire window. The comparison admits a miss only if
        # the gap is stale and the suffix was actually indexed.
        body = [
            words[start + 8], words[start], words[start + 4], words[start + 20],
            words[start + 28],
        ]
        if preserve_copy:
            body.extend((words[start + 12], 0x9A853205))  # csel x5, x16, x5, lo
        body.extend((words[start + 32], 0xFA4822E2))  # ccmp x23, x8, #2, hs
        body.append(code.branch(B_LO, start + 4 * len(body), miss))
        body.extend([NOP] * (10 - len(body)))
        patch.update((start + 4 * index, word) for index, word in enumerate(body))
    return patch, checked


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("prefix-first", "fallthrough-initial", "fallthrough-both",
                                      "fallthrough-lazy", "suffix-boundary"))
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    baseline = json.loads((stage / "starting-qualification.json").read_text())
    report = json.loads(Path(baseline["qualified_report"]).with_name("summary.json").read_text())
    pin = report["pins"]["variants"][report["full"]["variant"]]
    old = Path(baseline["artifact"])
    native = Path(baseline["parser_native"])
    worker = Path(baseline["worker"])
    obj, image = (old / "program.o").read_bytes(), worker.read_bytes()
    assert (digest(obj), digest(image)) == (pin["object"], pin["worker"])
    region = (native / "region.bin").read_bytes()
    extension = Path(baseline["parser_extension"]).read_bytes()
    extension_at = baseline["parser_extension_offset"]
    end = extension_at + len(extension)
    assert (len(region), extension_at, end) == (117880, 118256, 119244)

    objects = run_path(str(root / "parser-spill-attribution/replay/replace-region.py"))
    symbols = run_path(str(root / "guarded-history-fill/check-link.py"))["symbols"](worker)
    section = run_path(str(root / "linear-history-refill/check-anchor.py"))["segment_section"]
    origin = symbols[PARSER]
    text_origin, linked = section(image, b"__TEXT", b"__text")
    linked_offset = origin - text_origin
    assert linked[linked_offset + extension_at:linked_offset + end] == extension
    absolute = {int(addr, 16): line for addr, line in re.findall(
        r"^([0-9a-f]+)\t(.+)$", check_output(["/usr/bin/otool", "-tv", worker], text=True), re.M
    )}
    intervals = ((0, len(region)), (extension_at, 118932), (119040, 119080), (119088, end))
    asm = {at - origin: line for at, line in absolute.items()
           if any(lo <= at - origin < hi for lo, hi in intervals)}
    assert len(asm) * 4 == sum(hi - lo for lo, hi in intervals)
    words = {at: unpack_from("<I", blob, at - start)[0]
             for start, blob in ((0, region), (extension_at, extension))
             for at in range(start, start + len(blob), 4)}

    frame = run_path(str(root / "literal-admission/inspect-private-frame.py"))
    helper = run_path(str(root / "literal-admission/advance-literal.py"))
    live = run_path(str(root / "skip-match-work/liveness.py"))
    _, forbidden = frame["inspect_frame"](asm)
    targets, _ = frame["control_flow"](asm, origin, forbidden)
    release = run_path(str(root / "scan-input-backing/rewrite-scan-backing.py"))["release_calls"](
        asm, origin, targets, live, symbols["_mech_compact_release_owner"])
    proof = run_path(str(root / "suffix-distance-skip/parent-proof.py"))
    code = proof["Instructions"](asm, absolute, origin, frame, live, helper, release)
    if args.mode == "suffix-boundary":
        changes, checked = read_suffix_before_boundary(words, code)
    else:
        changes, checked = {}, {}
        for name, probe in (("initial", INITIAL), ("lookahead", LAZY)):
            if args.mode == "fallthrough-lazy" and probe == INITIAL:
                continue
            use_fallthrough = args.mode in ("fallthrough-both", "fallthrough-lazy") or (
                args.mode == "fallthrough-initial" and probe == INITIAL)
            rewrite = fall_through_on_rejection if use_fallthrough else test_prefix_first
            patch, checked[name] = rewrite(probe, words, code)
            assert not changes.keys() & patch.keys()
            changes.update(patch)

    relocs = native / "region.relocs"
    assert not changes.keys() & objects["read_region_relocations"](relocs).keys()
    layout = json.loads((root / "hot-output-appends/hot-coalesced-count-update/object-report.json").read_text())
    text, _, _ = objects["locate_sections_and_symbols"](obj)
    start = text[2] + layout["body_offset"]
    assert obj[start:start + len(region)] == region
    updated, receipt = bytearray(obj), []
    for at, word in sorted(changes.items()):
        old_word = words[at]
        assert old_word == unpack_from("<I", linked, linked_offset + at)[0]
        if old_word != word:
            pack_into("<I", updated, start + at, word)
            receipt.append({"offset": at, "old": old_word, "new": word})

    out = args.output or stage / args.mode
    out.mkdir()
    (out / "native").mkdir()
    new_region = updated[start:start + len(region)]
    (out / "program.o").write_bytes(updated)
    (out / "native/region.bin").write_bytes(new_region)
    (out / "native/region.relocs").write_bytes(relocs.read_bytes())
    (out / "native/extension.bin").write_bytes(extension)
    print(json.dumps({"candidate_code": digest(new_region), "extension_start": extension_at,
                      "refill_code": digest((Path(baseline["refill_native"]) / "region.bin").read_bytes()),
                      "word_changes": receipt, "proof": checked}, indent=2))


if __name__ == "__main__":
    main()
