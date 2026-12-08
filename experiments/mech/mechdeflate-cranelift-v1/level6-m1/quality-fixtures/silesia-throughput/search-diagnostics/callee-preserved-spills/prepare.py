"""Prepare an isolated AArch64 compiler for preserved integer spill registers."""

from difflib import unified_diff
from pathlib import Path
from shutil import copy2, copytree


def once(text, a, b):
    assert text.count(a) == 1, a
    return text.replace(a, b, 1)


V_CODE = """
    // The ISA may refine a whole-register clobber after allocation for a
    // physical register exclusively occupied by a narrower, preserved value.
    pub(crate) fn remove_postallocation_clobbers(&mut self, inst: InsnIndex, preserved: PRegSet) {
        if let Some(clobbers) = self.clobbers.get_mut(&inst) {
            for register in preserved {
                clobbers.remove(register);
            }
        }
    }
"""


def vcode(text):
    index = text.index("    fn compute_clobbers_and_function_calls(")
    return text[:index] + V_CODE.lstrip("\n") + "\n" + text[index:]


def cache(text):
    text = once(text, "//! Store private integer spill cells in otherwise unused caller-saved FP registers.",
                "//! Store private integer spill cells in otherwise unused FP registers.")
    text = once(text, "use crate::machinst::{CallType, MachInst, VCode};",
                "use crate::machinst::{CallInfo, CallType, MachInst, VCode};")
    text = once(text, "    pub retained_pair_reads: usize,",
                "    pub retained_pair_reads: usize,\n    pub preserved_calls: usize,")
    text = once(text, "retained_pair_reads={}\\n", "retained_pair_reads={}\\npreserved_calls={}\\n")
    text = once(text, "            self.retained_pair_reads\n", "            self.retained_pair_reads,\n            self.preserved_calls\n")
    text = once(text, "pub(super) fn apply(\n    code: &VCode<Inst>,",
                "pub(super) fn apply(\n    code: &mut VCode<Inst>,")
    text = once(text, "    let mut call_aware = false;",
                "    let mut call_aware = false;\n    let mut all_calls_preserve = true;\n    let mut preserving_calls = Vec::new();")
    text = once(text, "                call_aware = true;",
                """                call_aware = true;
                if preserves_low_fp_across_call(&code[inst]) {
                    preserving_calls.push(inst);
                } else {
                    all_calls_preserve = false;
                }""")
    before = """    // Use only normal allocatable caller-saved FP registers. These are absent
    // from every operand, edit and implicit clobber in this entire leaf body.
    let available = code.abi.machine_env().preferred_regs_by_class[RegClass::Float as usize];"""
    after = """    let use_saved_registers = call_aware && all_calls_preserve;
    let class = RegClass::Float as usize;
    let machine = code.abi.machine_env();
    // The edits use only the low 64 bits of each register. The selected
    // registers are absent from every original operand and edit.
    let available = if use_saved_registers {
        machine.non_preferred_regs_by_class[class]
    } else {
        machine.preferred_regs_by_class[class]
    };
    let needs_mirror = call_aware && !use_saved_registers;"""
    text = once(text, before, after)
    text = once(text, "                if call_aware {\n                    cell.reads",
                "                if needs_mirror {\n                    cell.reads")
    text = once(text, "            mirrored: call_aware || mirrored_cells[slot],",
                "            mirrored: needs_mirror || mirrored_cells[slot],")
    text = once(text, "    if call_aware {\n        return mirror_in_call_free_paths(",
                "    if needs_mirror {\n        return mirror_in_call_free_paths(")
    marker = "    // Each selected physical cell has one dedicated register"
    text = once(text, marker,
                """    let preserved_calls = if use_saved_registers && !assignments.is_empty() {
        let mut preserved = PRegSet::default();
        for assignment in &assignments {
            assert!((8..=15).contains(&assignment.register.hw_enc()));
            preserved.add(assignment.register);
        }
        // The register allocator modeled a full vector clobber. The
        // checker now sees the exact clobber for the low half assigned
        // exclusively to these spill edits. The edits' destinations drive
        // the normal prologue saves and epilogue restores.
        for &call in &preserving_calls {
            code.remove_postallocation_clobbers(call, preserved);
        }
        preserving_calls.len()
    } else {
        0
    };
    output.stats.edits_count = output.edits.len();
""" + marker)
    text = once(text, "        retained_pair_reads,\n    }\n}",
                "        retained_pair_reads,\n        preserved_calls,\n    }\n}")
    text = once(text, "        retained_pair_reads: 0,\n    }\n}",
                "        retained_pair_reads: 0,\n        preserved_calls: 0,\n    }\n}")
    text = once(text, "fn invalidates_call_cache(",
                """fn preserves_low_fp_across_call(inst: &Inst) -> bool {
    fn ordinary_apple_call<T>(info: &CallInfo<T>) -> bool {
        info.caller_conv == CallConv::AppleAarch64
            && info.callee_conv == CallConv::AppleAarch64
            && info.try_call_info.is_none()
            && !info.patchable
    }

    match inst {
        Inst::Call { info } => ordinary_apple_call(info),
        Inst::CallInd { info } => ordinary_apple_call(info),
        _ => false,
    }
}

fn invalidates_call_cache(""")
    return text


def backend(text):
    return once(text, "let (vcode, mut regalloc_result) = self.compile_vcode(func, domtree, ctrl_plane)?;",
                "let (mut vcode, mut regalloc_result) = self.compile_vcode(func, domtree, ctrl_plane)?;"
                ).replace("fp_spill_cache::apply(\n                    &vcode,",
                          "fp_spill_cache::apply(\n                    &mut vcode,")


def main():
    stage = Path(__file__).resolve().parent
    reference = stage.parent / "bounded-address-cursor"
    copytree(reference / "cranelift-codegen", stage / "cranelift-codegen", symlinks=True)
    copytree(reference / "gpu", stage / "gpu", symlinks=True)
    changes = {
        "cranelift-codegen/src/machinst/vcode.rs": vcode,
        "cranelift-codegen/src/isa/aarch64/fp_spill_cache.rs": cache,
        "cranelift-codegen/src/isa/aarch64/mod.rs": backend,
    }
    patches = []
    for file, transform in changes.items():
        path = stage / file
        assert path.resolve().is_relative_to(stage)
        before = path.read_text()
        after = transform(before)
        patches.extend(unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True),
                                    fromfile=f"a/{file}", tofile=f"b/{file}"))
        path.write_text(after)
    (stage / "callee-preserved-spills.patch").write_text("".join(patches))
    for name in ("build-compiler.py", "emit-mirrors.py", "ranked-stack-reloads.json",
                 "check-mirrors.py", "call-path-witness.rs.in", "verify.py"):
        copy2(reference / name, stage / name)


if __name__ == "__main__":
    main()
