"""Remove redundant checked arithmetic in the frozen Level 6 writer."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from struct import pack_into, unpack_from
from subprocess import check_output


PARSER = "_mech_guarded_history_fill_parser"
B_HS = 0x54000002
NOP = 0xD503201F


def digest(data):
    return sha256(data).hexdigest()


def shift_writer_fields(words, code):
    start = 81076
    a = code.address
    code.expect(start, "lsr x28, x23, #16", "and x28, x28, #0x3f", "lsl x20, x20, x28",
                "orr x26, x26, x20", "lsr x20, x22, #24", "and x22, x20, #0x3f",
                "lsl x22, x26, x22", "orr x28, x24, x22", "lsr x22, x23, #24", "and x22, x22, #0xff",
                "add x24, x20, x22", "str x24, [sp, #0x9f8]", "cmp x25, x0", "str x0, [sp, #0xa00]",
                f"b.hs {a(81420)}")
    for at in range(start + 4, 81136, 4):
        predecessors = {at - 4, 81368} if at == 81124 else {at - 4}
        assert code.parents[at] == predecessors, (at, code.parents[at])
    code.expect(81368, f"b {a(81124)}")

    # A 64-bit variable shift already truncates its count to six bits.
    # Both field registers are overwritten before they have another use.
    distance_shift = (words[81100] & ~(31 << 16)) | (20 << 16)
    extra_width = 0xD3400000 | (24 << 16) | (31 << 10) | (23 << 5) | 22  # ubfx x22, x23, #24, #8
    body = (words[81076], words[81084], words[81088], words[81092], distance_shift, words[81104],
            extra_width, words[81116], words[81120], words[81124], words[81128],
            code.relocate(words, 81132, 81120), NOP, NOP, NOP)
    patch = {start + 4 * index: word for index, word in enumerate(body)}
    patch[81368] = code.branch(words[81368], 81368, 81112)
    return patch


def compact_checks(words, code):
    patch, checked = {}, {}
    a = code.address
    for at, register, fail, finish in ((22824, 19, 97820, 22860), (81452, 28, 113800, 81476)):
        code.expect(at, f"cset x{register}, hs", f"uxtb w{register}, w{register}",
                    f"cmp w{register}, #0x0", f"b.ne {a(fail)}")
        assert code.asm[at - 4].startswith("adds")
        assert code.asm[finish].startswith("b\t")
        for pos in range(at, finish + 4, 4):
            assert code.parents[pos] == {pos - 4}, (pos, code.parents[pos])
        flags = code.live["NZCV"]
        checked[at] = {branch: code.dead(branch, register, flags) for branch in (fail, at + 16)}
        # Every use of the manufactured boolean was in the same branch.
        # The hot continuation has no other entries and keeps its order.
        patch[at] = code.branch(B_HS, at, fail)
        move = range(at + 16, finish + 4, 4)
        patch.update((source - 12, code.relocate(words, source, source - 12)) for source in move)
        patch.update((pos, NOP) for pos in range(finish - 8, finish + 4, 4))

    code.expect(81976, "cmp x22, #0x4", "cset x0, hs", "str x0, [sp, #0xa48]",
                "cmp x22, #0x4", f"b.lo {a(82036)}")
    for pos in range(81980, 81996, 4):
        assert code.parents[pos] == {pos - 4}
    patch[81988] = code.relocate(words, 81992, 81988)
    patch[81992] = NOP
    return patch, checked


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("bitfields", "writer"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    start = json.loads((stage / "starting-qualification.json").read_text())
    report = json.loads(Path(start["qualified_report"]).with_name("summary.json").read_text())
    pin = report["pins"]["variants"][report["full"]["variant"]]
    artifact = Path(start["artifact"])
    native = Path(start["parser_native"])
    worker = Path(start["worker"])
    object_code, image = (artifact / "program.o").read_bytes(), worker.read_bytes()
    assert (digest(object_code), digest(image)) == (pin["object"], pin["worker"])
    region = (native / "region.bin").read_bytes()
    assert digest(region) == report["full"]["transform"]["candidate_code"]
    extension = Path(start["parser_extension"]).read_bytes()
    extension_at = start["parser_extension_offset"]
    assert (len(region), extension_at, len(extension)) == (117880, 118256, 988)

    objects = run_path(str(root / "parser-spill-attribution/replay/replace-region.py"))
    symbols = run_path(str(root / "guarded-history-fill/check-link.py"))["symbols"](worker)
    section = run_path(str(root / "linear-history-refill/check-anchor.py"))["segment_section"]
    origin = symbols[PARSER]
    text_origin, linked = section(image, b"__TEXT", b"__text")
    absolute = {int(addr, 16): line for addr, line in re.findall(
        r"^([0-9a-f]+)\t(.+)$", check_output(["/usr/bin/otool", "-tv", worker], text=True), re.M
    )}
    intervals = ((0, len(region)), (extension_at, 118932), (119040, 119080), (119088, extension_at + len(extension)))
    asm = {at - origin: line for at, line in absolute.items()
           if any(lo <= at - origin < hi for lo, hi in intervals)}
    assert len(asm) * 4 == sum(hi - lo for lo, hi in intervals)
    words = {at: unpack_from("<I", region, at)[0] for at in range(0, len(region), 4)}
    frame = run_path(str(root / "literal-admission/inspect-private-frame.py"))
    helper = run_path(str(root / "literal-admission/advance-literal.py"))
    live = run_path(str(root / "skip-match-work/liveness.py"))
    _, forbidden = frame["inspect_frame"](asm)
    targets, _ = frame["control_flow"](asm, origin, forbidden)
    release = run_path(str(root / "scan-input-backing/rewrite-scan-backing.py"))["release_calls"](
        asm, origin, targets, live, symbols["_mech_compact_release_owner"])
    tools = run_path(str(root / "suffix-distance-skip/parent-proof.py"))
    code = tools["Instructions"](asm, absolute, origin, frame, live, helper, release)
    changes = shift_writer_fields(words, code)
    checked = {}
    if args.mode == "writer":
        controls, checked = compact_checks(words, code)
        assert not controls.keys() & changes.keys()
        changes.update(controls)

    relocs = native / "region.relocs"
    assert not changes.keys() & objects["read_region_relocations"](relocs).keys()
    layout = json.loads((root / "hot-output-appends/hot-coalesced-count-update/object-report.json").read_text())
    text, _, _ = objects["locate_sections_and_symbols"](object_code)
    base = text[2] + layout["body_offset"]
    assert object_code[base:base + len(region)] == region
    updated, receipt = bytearray(object_code), []
    for offset, new in sorted(changes.items()):
        old = words[offset]
        assert old == unpack_from("<I", linked, origin - text_origin + offset)[0]
        if old != new:
            pack_into("<I", updated, base + offset, new)
            receipt.append({"offset": offset, "old": old, "new": new})
    out = stage / args.mode
    out.mkdir()
    (out / "native").mkdir()
    modified = updated[base:base + len(region)]
    (out / "program.o").write_bytes(updated)
    (out / "native/region.bin").write_bytes(modified)
    (out / "native/region.relocs").write_bytes(relocs.read_bytes())
    (out / "native/extension.bin").write_bytes(extension)
    print(json.dumps({"candidate_code": digest(modified), "extension_start": extension_at,
                      "refill_code": digest((Path(start["refill_native"]) / "region.bin").read_bytes()),
                      "word_changes": receipt, "proof": {"checked_exits": checked}}, indent=2))


if __name__ == "__main__":
    main()
