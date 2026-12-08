"""Admit four-byte-minimum searches without reading the three-byte index."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from struct import pack_into, unpack_from
from subprocess import check_output


PARSER = "_mech_guarded_history_fill_parser"
GATES = {"initial": 39172, "lookahead": 17052}


def digest(data):
    return sha256(data).hexdigest()


def check_gates(asm, origin, expect):
    def addr(offset):
        return f"{origin + offset:#x}"

    # On either short-entry path the floor must be strictly below three.
    # The long-only entry gives the original search its same floor and
    # predecessor. Each accepted candidate still compares at least four
    # bytes. That covers every candidate the three-byte filter can exclude.
    expect(asm, 39164, (
        "ldr x26, [sp, #0xb58]", "ldrh w0, [x16, x20, lsl #1]",
        "cmp x26, #0x4", f"b.hs {addr(39272)}",
    ))
    expect(asm, 39200, (
        "cmp x19, #0x2, lsl #12", "ccmp x26, #0x3, #0x2, ls", "orr w25, w25, w0",
        f"b.lo {addr(39236)}", f"tbz w25, #0xf, {addr(12780)}",
    ))
    expect(asm, 39272, (
        "cmp x0, #0x8, lsl #12", "mov x28, #0x41", "ccmp x26, x28, #0x2, lo",
        f"b.lo {addr(12780)}", f"b {addr(39256)}",
    ))
    expect(asm, 12780, ("mov x21, x26", "mov x19, #0x0", "mov x1, #0x23", f"b {addr(12872)}"))
    expect(asm, 17048, ("ldrh w0, [x21, x20, lsl #1]", "cmp x19, #0x4", f"b.hs {addr(17124)}"))
    expect(asm, 17088, (
        "cmp x20, #0x8, lsl #12", "ccmp x19, #0x3, #0x2, lo", "orr w26, w26, w0", "cset x27, lo",
        f"tbz w26, #0xf, {addr(17156)}",
    ))
    expect(asm, 17124, (
        "cmp x0, #0x8, lsl #12", f"b.hs {addr(17684)}", "mov x20, #0x8000",
        "mov x27, #0x0", f"b {addr(17156)}",
    ))
    expect(asm, 17188, ("mov x5, x28", f"cbnz x27, {addr(17404)}", f"b {addr(17144)}"))
    expect(asm, 17144, ("ldr x20, [sp, #0xb78]", "mov x2, #0x11", f"b {addr(17780)}"))
    expect(asm, 17780, ("mov x3, x19", "mov x4, x20", "mov x22, x0"))


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("initial", "lookahead", "both"))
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

    objects = run_path(str(root / "parser-spill-attribution/replay/replace-region.py"))
    symbols = run_path(str(root / "guarded-history-fill/check-link.py"))["symbols"](worker)
    section = run_path(str(root / "linear-history-refill/check-anchor.py"))["segment_section"]
    expect = run_path(str(root / "literal-admission/advance-literal.py"))["expect"]
    origin = symbols[PARSER]
    text_origin, linked = section(image, b"__TEXT", b"__text")
    asm = {int(addr, 16) - origin: line for addr, line in re.findall(
        r"^([0-9a-f]+)\t(.+)$", check_output(["/usr/bin/otool", "-tv", worker], text=True), re.M
    ) if 0 <= int(addr, 16) - origin < len(region)}
    check_gates(asm, origin, expect)

    relocs = native / "region.relocs"
    layout = json.loads((root / "hot-output-appends/hot-coalesced-count-update/object-report.json").read_text())
    header, _, _ = objects["locate_sections_and_symbols"](object_code)
    base = header[2] + layout["body_offset"]
    assert object_code[base:base + len(region)] == region
    selected = GATES if args.mode == "both" else {args.mode: GATES[args.mode]}
    assert not set(selected.values()) & objects["read_region_relocations"](relocs).keys()
    updated, receipt = bytearray(object_code), []
    for offset in sorted(selected.values()):
        old = unpack_from("<I", region, offset)[0]
        assert old == unpack_from("<I", linked, origin - text_origin + offset)[0]
        immediate = 4095 << 10
        assert (old & immediate) == 4 << 10
        new = (old & ~immediate) | (3 << 10)
        pack_into("<I", updated, base + offset, new)
        receipt.append({"offset": offset, "old": old, "new": new})
    out = stage / args.mode
    out.mkdir()
    (out / "native").mkdir()
    modified = updated[base:base + len(region)]
    (out / "program.o").write_bytes(updated)
    (out / "native/region.bin").write_bytes(modified)
    (out / "native/region.relocs").write_bytes(relocs.read_bytes())
    (out / "native/extension.bin").write_bytes(Path(start["parser_extension"]).read_bytes())
    print(json.dumps({"candidate_code": digest(modified), "extension_start": start["parser_extension_offset"],
                      "refill_code": digest((Path(start["refill_native"]) / "region.bin").read_bytes()),
                      "word_changes": receipt, "proof": {"selected_gates": selected, "new_floor": 3}}, indent=2))


if __name__ == "__main__":
    main()
