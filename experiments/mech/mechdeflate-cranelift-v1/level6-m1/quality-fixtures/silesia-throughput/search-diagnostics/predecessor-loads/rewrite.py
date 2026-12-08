"""Reduce dependent predecessor work in the frozen Level 6 search."""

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
DISPATCH = "_mech_full_window_parser_dispatch"
B = 0x14000000
B_NE = 0x54000001
B_LO = 0x54000003
B_HI = 0x54000008


def digest(data):
    return sha256(data).hexdigest()


def registers(word, rt, rn, rm):
    return (word & ~0x1F03FF) | (rm << 16) | (rn << 5) | rt


def limit_compare(reg, blocks):
    return 0xF140001F | (blocks << 10) | (reg << 5)


def tbnz(reg, bit, at, target):
    delta = target - at
    assert delta % 4 == 0 and -(1 << 15) <= delta < 1 << 15
    return 0x37000000 | (bit << 19) | (((delta // 4) & 0x3FFF) << 5) | reg


@dataclass(frozen=True)
class Search:
    begin: int
    miss: int
    budget: int
    bias: int
    data: int
    key: int
    difference: int
    finish: int


INITIAL = Search(13060, 13424, 1, 21, 4, 2, 5, 13440)
LOOKAHEAD = Search(17976, 18340, 2, 20, 6, 5, 7, 18812)


def carry_next_word(words, code, search, stub):
    a, branch = code.address, code.branch
    begin, miss = search.begin, search.miss
    restart, full = begin - 4, begin - 20
    bias, data, key, difference, budget = (
        f"x{reg}" for reg in (search.bias, search.data, search.key, search.difference, search.budget)
    )
    code.expect(restart, "mov x26, x27")
    code.expect(begin, f"ldr {data}, [{bias}, x26]", "and x27, x26, #0xffff", f"eor {difference}, {data}, {key}",
                "ldrh w27, [x16, x27, lsl #1]", "sub x27, x26, x27", f"mov {data}, #0x8",
                f"cbz {difference}, {a(full)}", f"bic x22, {difference}, x23",
                f"cbnz x22, {a(miss)}", f"rbit x22, {difference}")
    old_budget_exit = miss + 16 if search == INITIAL else search.finish
    code.expect(miss, f"subs {budget}, {budget}, #0x1", f"b.ls {a(old_budget_exit)}", "cmp x27, x0",
                f"b.hs {a(restart)}")
    assert code.parents[restart] == {miss + 12}
    assert code.parents[miss + 12] == {miss + 8}
    assert code.parents[miss + 8] == {miss + 4}
    if search == INITIAL:
        code.expect(12928, "add x19, x4, x24", "sub x21, x4, #0x10, lsl #12")
        code.expect(13440, f"cbnz x3, {a(16620)}", f"b {a(39336)}")
    else:
        code.expect(17836, "ldr x20, [sp, #0xc38]", "add x19, x20, x28",
                    "ldr x16, [sp, #0x380]", "sub x20, x20, #0x10, lsl #12")
        code.expect(miss + 16, f"cbz x4, {a(21680)}", f"b {a(search.finish + 4)}")
        code.expect(search.finish, f"cbz x4, {a(21680)}")
    flags = code.live["NZCV"]
    checked = {target: code.dead(target, flags) for target in (restart, search.finish, full)}

    # The original edge has already checked the next position against
    # X0. With X0 at least 131072, subtracting any halfword gap from
    # a live position still leaves an encoded position above 65536.
    # The extra load is therefore inside the same input backing, even
    # on the terminal miss. Each subsequent visit checks the old cutoff.
    loop, hit, exit_at = stub + 16, stub + 64, stub + 76
    # The old loop sets the loaded-word register to eight. Restore
    # that value on every exit because lookahead's downstream calls
    # can still read it. The loop edge carries the early word.
    body = (
        limit_compare(0, 32), branch(B_LO, stub + 4, restart), words[restart], words[begin],
        words[begin + 4], words[begin + 8], words[begin + 12], words[begin + 16],
        registers(words[begin], search.data, search.bias, 27), words[begin + 28],
        branch(words[begin + 32] ^ 0x01000000, stub + 40, hit), words[miss],
        0xFA408360,  # ccmp x27, x0, #0, hi
        branch(B_LO, stub + 52, exit_at), words[restart], branch(B, stub + 60, loop),
        words[begin + 20], branch(words[begin + 24], hit + 4, full), branch(B, hit + 8, begin + 36),
        words[begin + 20], branch(B, exit_at + 4, search.finish),
    )
    patch = {miss + 12: branch(words[miss + 12], miss + 12, stub)}
    patch.update({stub + 4 * index: word for index, word in enumerate(body)})
    return patch, {"entry": stub, "minimum_shifted_position": 2 * 65536,
                   "next_word": stub + 32, "confirmed_dead_values": checked}


def keep_initial_loop_in_place(words, code, stub):
    begin, miss, restart, full, finish = 13060, 13424, 13056, 13040, 13440
    _, checked = carry_next_word(words, code, INITIAL, stub)
    a, branch = code.address, code.branch
    code.expect(13020, f"b {a(begin)}")
    code.expect(13032, "ldr x2, [x19]", f"b {a(begin)}")
    code.expect(13048, "mov x26, x27", "cmp x26, x0")
    assert code.parents[begin] == {13020, restart}
    assert not code.reached.intersection((13032, 13036, 13048, 13052))
    assert not code.targets.intersection(range(begin + 4, begin + 52, 4))
    checked["loaded_word_dead_on_partial"] = code.dead(begin + 36, 4)
    checked["loaded_word_dead_on_miss"] = code.dead(finish, 4)
    flags = code.live["NZCV"]
    checked["entry_flags_dead"] = code.dead(begin, flags)

    # The two admission branches establish the same minimum on the
    # first and every subsequent position. The common restart can
    # bypass the first load because the previous visit fetched it.
    slow, slow_miss = stub + 20, stub + 64
    cmp_candidate = registers(words[miss + 8], 31, 26, 0)
    body = (
        limit_compare(0, 32), branch(B_LO, stub + 4, slow),
        cmp_candidate, branch(B_LO, stub + 12, slow), branch(B, stub + 16, begin),
        *(words[at] for at in range(begin, begin + 24, 4)),
        branch(words[begin + 24], slow + 24, full), words[begin + 28],
        branch(words[begin + 32], slow + 32, slow_miss),
        branch(B, slow + 36, begin + 36), 0,
        words[miss], branch(words[miss + 4], slow_miss + 4, finish), words[miss + 8],
        branch(B_LO, slow_miss + 12, finish), words[restart], branch(B, slow_miss + 20, slow),
    )
    patch = {
        13020: branch(B, 13020, stub),
        13032: words[begin + 20],
        13036: branch(B, 13036, full),
        13048: words[restart],
        13052: branch(B, 13052, begin + 4),
        begin + 20: registers(words[begin], 4, 21, 27),
        begin + 24: words[begin + 28],
        begin + 28: branch(words[begin + 32], begin + 28, miss),
        begin + 32: branch(words[begin + 24], begin + 32, 13032),
        miss + 12: branch(words[miss + 12], miss + 12, 13048),
    }
    patch.update({stub + 4 * index: word for index, word in enumerate(body)})
    checked.update({"admission": stub, "fallback": slow, "next_word": begin + 20})
    return patch, checked


def reject_sole_suffix(words, code, stub, preserve, near_gate):
    a, branch = code.address, code.branch
    ready, normal, accept = 118928, 12996, 16620
    states = preserve(code)
    code.expect(118888, "sub x22, x25, #0x3", "add x23, x24, x22", "ldr x8, [sp, #0x2d8]",
                "cmp x23, x8", f"b.hs {a(normal)}", "and x27, x23, #0xffff", "mov x2, x16",
                "ldrh w27, [x16, x27, lsl #1]", "cmp x27, #0x8, lsl #12",
                f"b.hs {a(accept)}", f"b {a(normal)}")
    for at in range(118892, ready + 4, 4):
        assert code.parents[at] == {at - 4}
    code.expect(13128, "ldr w20, [x19]")
    code.expect(13168, "ldr w22, [x4, x26]")
    flags = code.live["NZCV"]
    checked = {target: code.dead(target, 20, 27, flags) for target in (normal, accept)}

    # A live suffix at distance D can improve the result only if it
    # can start at or after the first unseen distance and has the same
    # four-byte prefix. Older suffixes are impossible once the summed
    # gap is outside the window. Leave the original visit budget alone
    # on all other edges.
    body = (
        limit_compare(27, 4), branch(B_LO, stub + 4, normal),
        limit_compare(24, 8), branch(B_LO, stub + 12, normal),
        registers(words[13076], 20, 23, 27),
        (words[13064] & ~0x3FF) | (20 << 5) | 20,
        registers(words[13072], 20, 16, 20),
        0x8B1B0294,  # add x20, x20, x27
        limit_compare(20, 8), branch(B_LO, stub + 36, normal),
        registers(words[13076], 20, 28, 27),
        0xEB1A029F,  # cmp x20, x26
        branch(B_HI, stub + 48, accept),
        registers(words[13168], 27, 21, 20), words[13128],
        0x6B1B029F,  # cmp w20, w27
        branch(B_NE, stub + 64, accept), branch(B, stub + 68, normal),
    )
    patch = {ready: branch(B, ready, stub)}
    patch.update({stub + 4 * index: word for index, word in enumerate(body)})
    if near_gate:
        # The halfword range gives these two bits distinct meanings.
        # Only the distant live entries enter the new proof. The
        # normal predecessor walk keeps its original direct branch.
        patch[118920] = tbnz(27, 15, 118920, stub)
        patch[118924] = tbnz(27, 14, 118924, stub + 8)
        patch[ready] = words[ready]
        patch[stub] = branch(B, stub, accept)
        patch[stub + 4] = 0
    return patch, {"entry": stub, "minimum_suffix_gap": 16384, "retry_states": states,
                   "confirmed_dead_values": checked, "near_gate": near_gate}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("pipelined", "pipelined-initial", "inline-pipeline", "sole-far", "sole-guard"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    start = json.loads((stage / "starting-qualification.json").read_text())
    previous = Path(start["qualified_report"]).parent
    report = json.loads((previous / "summary.json").read_text())
    pin = report["pins"]["variants"][report["full"]["variant"]]
    artifact = Path(start["artifact"])
    native = Path(start["parser_native"])
    worker = Path(start["worker"])
    obj, image = (artifact / "program.o").read_bytes(), worker.read_bytes()
    assert (digest(obj), digest(image)) == (pin["object"], pin["worker"])
    region = (native / "region.bin").read_bytes()
    extension = Path(start["parser_extension"]).read_bytes()
    extension_at = start["parser_extension_offset"]
    end = extension_at + len(extension)
    assert digest(region) == report["full"]["transform"]["candidate_code"]
    assert (len(region), extension_at, end) == (117880, 118256, 119244)

    objects = run_path(str(root / "parser-spill-attribution/replay/replace-region.py"))
    symbols = run_path(str(root / "guarded-history-fill/check-link.py"))["symbols"](worker)
    section = run_path(str(root / "linear-history-refill/check-anchor.py"))["segment_section"]
    origin, dispatch = symbols[PARSER], symbols[DISPATCH]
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
    words = {at: unpack_from("<I", blob, at - base)[0]
             for base, blob in ((0, region), (extension_at, extension))
             for at in range(base, base + len(blob), 4)}
    frame = run_path(str(root / "literal-admission/inspect-private-frame.py"))
    helper = run_path(str(root / "literal-admission/advance-literal.py"))
    live = run_path(str(root / "skip-match-work/liveness.py"))
    _, forbidden = frame["inspect_frame"](asm)
    targets, _ = frame["control_flow"](asm, origin, forbidden)
    release = run_path(str(root / "scan-input-backing/rewrite-scan-backing.py"))["release_calls"](
        asm, origin, targets, live, symbols["_mech_compact_release_owner"])
    proof = run_path(str(root / "suffix-distance-skip/parent-proof.py"))
    code = proof["Instructions"](asm, absolute, origin, frame, live, helper, release)
    assert words[118920] == limit_compare(27, 8)
    assert registers(words[13076], 27, 26, 27) == words[13076]
    stub = (end + 15) & ~15
    if args.mode in ("sole-far", "sole-guard"):
        changes, checked = reject_sole_suffix(words, code, stub, proof["prove_accepted_retry"],
                                              args.mode == "sole-guard")
    elif args.mode == "inline-pipeline":
        changes, checked = keep_initial_loop_in_place(words, code, stub)
    else:
        changes, initial = carry_next_word(words, code, INITIAL, stub)
        checked = {"initial": initial}
        if args.mode != "pipelined-initial":
            patch, checked["lookahead"] = carry_next_word(words, code, LOOKAHEAD, max(changes) + 4)
            assert not changes.keys() & patch.keys()
            changes.update(patch)
    relocs = native / "region.relocs"
    assert not changes.keys() & objects["read_region_relocations"](relocs).keys()
    layout = json.loads((root / "hot-output-appends/hot-coalesced-count-update/object-report.json").read_text())
    text, _, _ = objects["locate_sections_and_symbols"](obj)
    base = text[2] + layout["body_offset"]
    assert obj[base:base + len(region)] == region
    assert obj[base + extension_at:base + end] == extension
    assert not any(obj[base + end:base + dispatch - origin])
    new_end = max(changes) + 4
    assert new_end <= dispatch - origin
    updated, receipt = bytearray(obj), []
    for at, word in sorted(changes.items()):
        assert at < len(region) or extension_at <= at < end or stub <= at < new_end
        old = unpack_from("<I", obj, base + at)[0]
        assert old == unpack_from("<I", linked, linked_offset + at)[0]
        if old != word:
            pack_into("<I", updated, base + at, word)
            receipt.append({"offset": at, "old": old, "new": word})

    out = stage / args.mode
    out.mkdir()
    (out / "native").mkdir()
    modified = updated[base:base + len(region)]
    (out / "program.o").write_bytes(updated)
    (out / "native/region.bin").write_bytes(modified)
    (out / "native/region.relocs").write_bytes(relocs.read_bytes())
    (out / "native/extension.bin").write_bytes(updated[base + extension_at:base + new_end])
    print(json.dumps({"candidate_code": digest(modified), "extension_start": extension_at,
                      "refill_code": digest((Path(start["refill_native"]) / "region.bin").read_bytes()),
                      "word_changes": receipt, "proof": checked}, indent=2))


if __name__ == "__main__":
    main()
