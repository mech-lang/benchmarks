"""Use one pair of hash heads for a run of byte-identical refill groups."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
from subprocess import run

SYMBOL = "_mech_linear_history_refill_kernel"

SAMPLE = """    cmp    x4, #1024
    b.lo   Lrefill
    lsr    x12, x4, #4
    and    x12, x12, #-4
    sub    x12, x12, #36
    mov    x13, x5
    mov    w10, wzr
    mov    w11, #16
Lsample:
    ldr    x14, [x13]
    add    x13, x13, x12
    eor    x15, x14, x14, ror #8
    cmp    x15, #0
    cinc   w10, w10, eq
    subs   w11, w11, #1
    b.ne   Lsample
    cmp    w10, #3
    b.lo   Lrefill
"""

COMMON_ENTRY = """    mov    w17, #0xa7bd
    movk   w17, #0x1e35, lsl #16
    b      Lrepeat
"""

PROBE = """    ldr    x11, [x5], #4
    eor    x0, x11, x11, ror #8
    cbz    x0, Lsame
    fmov   d0, x11
"""

REPEAT = """Lsame:
    mul    w12, w11, w17
    and    w10, w11, #0xffffff
    mul    w10, w10, w17
    lsr    w12, w12, #16
    lsr    w10, w10, #17
    ldrh   w13, [x1, w12, uxtw #1]
    ldrh   w14, [x6, w10, uxtw #1]
    sub    w13, w9, w13
    sub    w14, w9, w14
    mov    x15, #0x0001000100010001
    mov    x0, x15
    mov    x2, x15
    bfi    x0, x13, #0, #16
    bfi    x2, x14, #0, #16
    str    x0, [x8], #8
    str    x2, [x7], #8
    add    w9, w9, #4
    subs   x4, x4, #4
    b.eq   Lcommit
Lnext:
    ldr    x0, [x5]
    cmp    x0, x11
    b.ne   Lcommit
    add    x5, x5, #4
    str    x15, [x8], #8
    str    x15, [x7], #8
    add    w9, w9, #4
    subs   x4, x4, #4
    b.ne   Lnext
Lcommit:
    sub    w13, w9, #1
    strh   w13, [x1, w12, uxtw #1]
    strh   w13, [x6, w10, uxtw #1]
    cbnz   x4, Lrepeat
    ret
"""


def transform(control, *, gated):
    header, tail = control.split("Lrefill:\n", 1)
    base, constant = tail.split(".p2align 4\nLwindow:", 1)
    load = "    ldr    d0, [x5], #4"
    assert base.count(load) == 1
    copied = base.replace(load, PROBE.rstrip(), 1).replace("b.ne   Lrefill", "b.ne   Lrepeat")
    variants = "Lrefill:\n" + base + "\nLrepeat:\n" + copied
    return header + (SAMPLE if gated else "") + COMMON_ENTRY + variants + REPEAT + "\n.p2align 4\nLwindow:" + constant


def section(data, segment, section_name):
    count, = unpack_from("<I", data, 16)
    at = 32
    for _ in range(count):
        command, width = unpack_from("<II", data, at)
        if command == 0x19:
            sections, = unpack_from("<I", data, at + 64)
            for i in range(sections):
                row = at + 72 + 80 * i
                name, group, _, size, offset, _, _, relocations = unpack_from("<16s16sQQ4I", data, row)
                if group.rstrip(b"\0") == segment and name.rstrip(b"\0") == section_name:
                    assert offset + size <= len(data)
                    return offset, size, relocations
        at += width
    raise ValueError(section_name)


def build(root, destination, *, gated):
    reference = (root / "search-limit-cache/refill-vector.s").read_text()
    destination.mkdir()
    assembly = destination / "refill.s"
    assembly.write_text(transform(reference, gated=gated))
    stub = destination / "standalone.o"
    run(["/usr/bin/clang", "-arch", "arm64", "-c", assembly, "-o", stub], check=True)
    data = stub.read_bytes()
    at, size, relocations = section(data, b"__TEXT", b"__text")
    assert not relocations
    output = destination / "native"
    output.mkdir()
    (output / "region.bin").write_bytes(data[at:at + size])
    (output / "region.relocs").write_bytes(b"")
    return output


def digest(data):
    return sha256(data).hexdigest()


def symbol_table(data):
    count, = unpack_from("<I", data, 16)
    at = 32
    for _ in range(count):
        command, width = unpack_from("<II", data, at)
        if command == 2:
            return unpack_from("<II", data, at + 8)
        at += width
    raise ValueError("missing Mach-O symbol table")


def link_slot(root, destination, freeze):
    before = Path(freeze["refill_native"]) / "region.bin"
    old = before.read_bytes()
    proposed = (destination / "native/region.bin").read_bytes()
    original = Path(freeze["artifact"]) / "program.o"
    old_object = original.read_bytes()
    obj = run_path(str(root / "parser-spill-attribution/replay/replace-region.py"))
    address, symbols, names = obj["locate_sections_and_symbols"](old_object)
    origin, size, where, _, relocations, count, section_id = address
    assert origin == 0 and section_id == 1
    kernel_index = names.index(SYMBOL)
    kernel = symbols[kernel_index][-1]
    assert old_object[where + kernel: where + kernel + len(old)] == old
    kernel_calls = []
    for i in range(count):
        offset, flags = unpack_from("<II", old_object, relocations + i * 8)
        assert offset < size
        if flags & 0xffffff == kernel_index:
            assert flags >> 28 == 2
            instruction, = unpack_from("<I", old_object, where + offset)
            assert instruction & 0xfc000000 == 0x94000000
            kernel_calls.append(offset)
    assert kernel_calls

    # Append after existing text. The padding after the old refill also
    # contains the qualified parser's outlined instructions.
    extension = (size + 15) & -16
    total = (extension - size + len(proposed) + 127) & -128
    cut = where + size
    # The shared growth helper requires an interior cut. The last old
    # instruction has no symbol, so the symbol adjustment is identical.
    assert all(entry[2] != 1 or entry[-1] < size - 4 for entry in symbols)
    updated = bytearray(old_object)
    obj["grow_text_slot"](updated, cut - 4, total)
    updated[cut:cut] = (bytes(extension - size) + proposed).ljust(total, b"\0")
    sym_at, entries = symbol_table(updated)
    assert entries == len(symbols)
    pack_into("<Q", updated, sym_at + kernel_index * 16 + 8, extension)
    after_text, after_symbols, after_names = obj["locate_sections_and_symbols"](updated)
    assert after_names == names
    assert after_text[1] == size + total and after_text[4] == relocations + total
    assert updated[where:where + size] == old_object[where:where + size]
    assert all(after_symbols[i][-1] == entry[-1] for i, entry in enumerate(symbols)
               if entry[2] == 1 and i != kernel_index)
    assert updated[relocations + total:relocations + total + count * 8] == old_object[relocations:relocations + count * 8]

    target = destination / "program.o"
    target.write_bytes(updated)
    lab = root.parent
    home = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = home / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    output = destination / "worker"
    subprocess = ["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
                  lab / "fixture-host.o", lab / "fixture-mech.a", target, allocator, "-o", output]
    with (destination / "link.log").open("w") as log:
        run(subprocess, stdout=log, stderr=log, check=True)

    linked_bytes = run_path(str(root / "linear-history-refill/check-anchor.py"))["segment_section"]
    get_symbols = run_path(str(root / "guarded-history-fill/check-link.py"))["symbols"]
    active = Path(freeze["worker"])
    old_symbols, linked = get_symbols(active), get_symbols(output)
    text_base, worker_code = linked_bytes(output.read_bytes(), b"__TEXT", b"__text")
    old_base, baseline_code = linked_bytes(active.read_bytes(), b"__TEXT", b"__text")
    section_bias = linked[SYMBOL] - extension
    old_section_bias = old_symbols[SYMBOL] - kernel
    offset = section_bias - text_base
    old_offset = old_section_bias - old_base
    new_code = worker_code[offset + extension:offset + extension + len(proposed)]
    assert new_code == proposed
    assert baseline_code[old_offset + kernel:old_offset + kernel + len(old)] == old
    referenced = {unpack_from("<I", old_object, relocations + i * 8)[0] for i in range(count)}
    old_text = baseline_code[old_offset:old_offset + size]
    new_text = worker_code[offset:offset + size]
    assert len(old_text) == len(new_text) == size
    assert all(old_text[pc:pc + 4] == new_text[pc:pc + 4] for pc in range(0, size, 4) if pc not in referenced)
    for pc in kernel_calls:
        call, = unpack_from("<I", new_text, pc)
        delta = call & 0x03ffffff
        if delta & 0x02000000:
            delta -= 0x04000000
        assert call & 0xfc000000 == 0x94000000 and pc + delta * 4 == extension

    meta = {"old_bytes": len(old), "new_bytes": len(proposed), "base_kernel": digest(old),
            "kernel": digest(proposed), "object": digest(updated), "worker": digest(output.read_bytes()),
            "prior_offset": kernel, "linked_refill_offset": extension, "added_text_bytes": total,
            "kernel_calls": kernel_calls, "nonrelocation_instructions_equal": size // 4 - len(referenced)}
    (destination / "pins.json").write_text(json.dumps(meta, indent=2) + "\n")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--gated", action="store_true")
    cli.add_argument("--link-only", action="store_true")
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    freeze = json.loads((stage / "starting-qualification.json").read_text())
    if args.link_only:
        link_slot(root, args.output, freeze)
    else:
        build(root, args.output, gated=args.gated)


if __name__ == "__main__":
    main()
