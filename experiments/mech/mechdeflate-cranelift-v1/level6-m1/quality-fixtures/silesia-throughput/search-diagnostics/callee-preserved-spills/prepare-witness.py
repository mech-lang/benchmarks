"""Exercise the preserved halves across calls and check ABI restoration."""

from pathlib import Path

stage = Path(__file__).resolve().parent
path = stage / 'call-path-witness.rs.in'
source = path.read_text()
before = """        u32::from_le_bytes(word.try_into().unwrap()) & 0xfffffc00 == 0x9e660000"""
after = """        let opcode = u32::from_le_bytes(word.try_into().unwrap());
        opcode & 0xfffffc00 == 0x9e660000 && (8..=15).contains(&((opcode >> 5) & 31))"""
assert source.count(before) == 1
source = source.replace(before, after)
source = source.replace('let callback = clobber_callback as *const () as u64;',
                        'let callback = high_half_callback as *const () as u64;')
source = source.replace('            mirrored(input.as_ptr(), b.as_mut_ptr(), seed, callback);',
                        """            let errors = check_postallocated_callee_saves(
                mirrored, input.as_ptr(), b.as_mut_ptr(), seed, callback,
            );
            assert_eq!(errors, 0, "JIT function must restore every preserved half");""")
addition = """
unsafe extern "C" {
    fn check_postallocated_callee_saves(
        body: unsafe extern "C" fn(*const u64, *mut u64, u64, u64),
        input: *const u64, output: *mut u64, seed: u64, callback: u64,
    ) -> u64;
}

extern "C" fn high_half_callback(seed: u64) -> u64 {
    // The callback may destroy each upper half. Its Rust ABI still restores
    // the low half of any callee-saved vector register it uses.
    unsafe {
        std::arch::asm!(
            "ins v8.d[1], {seed}", "ins v9.d[1], {seed}",
            "ins v10.d[1], {seed}", "ins v11.d[1], {seed}",
            "ins v12.d[1], {seed}", "ins v13.d[1], {seed}",
            "ins v14.d[1], {seed}", "ins v15.d[1], {seed}",
            seed = in(reg) seed,
            lateout("v8") _, lateout("v9") _, lateout("v10") _, lateout("v11") _,
            lateout("v12") _, lateout("v13") _, lateout("v14") _, lateout("v15") _,
            options(nostack, nomem, preserves_flags),
        );
    }
    clobber_callback(seed)
}
"""
asm = [
    ".text", ".p2align 2", ".globl _check_postallocated_callee_saves",
    "_check_postallocated_callee_saves:",
    "stp x29, x30, [sp, #-80]!", "mov x29, sp",
]
for register in range(8, 16, 2):
    asm.append(f"stp d{register}, d{register + 1}, [sp, #{16 + (register - 8) * 8}]")
for register in range(8, 16):
    asm += [f"mov x9, #{216 + register}", f"fmov d{register}, x9"]
asm += ["mov x16, x0", "mov x0, x1", "mov x1, x2", "mov x2, x3", "mov x3, x4", "blr x16", "mov x0, #0"]
for register in range(8, 16):
    asm += [f"fmov x9, d{register}", f"cmp x9, #{216 + register}", "cset x10, ne", "orr x0, x0, x10"]
for register in range(8, 16, 2):
    asm.append(f"ldp d{register}, d{register + 1}, [sp, #{16 + (register - 8) * 8}]")
asm += ["ldp x29, x30, [sp], #80", "ret"]
global_asm = "std::arch::global_asm!(\n" + "".join(f'    "{line}",\n' for line in asm) + ");\n"
path.write_text(source + addition + global_asm)
