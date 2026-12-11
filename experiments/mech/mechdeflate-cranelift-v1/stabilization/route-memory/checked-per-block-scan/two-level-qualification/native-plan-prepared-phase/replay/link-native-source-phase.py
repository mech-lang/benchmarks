
from pathlib import Path
import json
import shlex
import subprocess
import sys

root = Path(__file__).parent
out = root / "native-source-phase"
metadata = json.loads((out / "metadata.json").read_text())
assert metadata["symbol"] == "mech_probe_prepared_phase"
assert metadata["concrete_heap_context"]
ports = metadata["inputs"]
assert len(ports) == 12
assert [port["type"]["words"] for port in ports] == [6,6,6,1,6,6,1,1,1,1,1,1]
assert metadata["input_words"] == 37
assert metadata["output_words"] == 27

code = (root/"source-derived-page"/"check.rs").read_text()
code = code.replace("use std::{env, fs, path::Path, time::Instant};",
"""use mech_core::ManagedMemoryBudget;
use mech_gpu::native_artifact::compact_runtime::{Heap, OwnerStorage, View, mech_compact_allocate};
use std::{env, fs, path::Path, time::Instant};""")
code = code.replace("fn mech_compact_closed_v1(input: *const u64, output: *mut u64) -> Status;",
"""fn mech_probe_prepared_phase(heap: *mut Heap<'_>, input: *const u64, output: *mut u64) -> Status;""")
a = code.index("fn next_match(")
b = code.index("struct Prior", a)
code = code[:a] + """
const FULL_WINDOW_MARGIN: usize = 623;

fn row<T>(items: &[T]) -> View {
    let len = items.len() as u64;
    [items.as_ptr() as u64, len, len, 1, len, 0]
}

fn alloc_row(heap: &mut Heap<'_>, capacity: u64, bytes: u64, initialized: u64) -> View {
    let mut view = [0; 6];
    let status = unsafe {
        mech_compact_allocate(heap, capacity, bytes, bytes, 1, view.as_mut_ptr())
    };
    assert_eq!(status, 0);
    view[1] = initialized;
    view[4] = initialized;
    view
}

fn selected_tokens(
    heap: &mut Heap<'_>, history: &serial::History, data: &[u8], begin: usize,
    through: usize, floor: u64, rows: [View; 2],
) -> [u64; 27] {
    let length = data.len() as u64;
    let mut args = [0u64; 37];
    args[..6].copy_from_slice(&row(data));
    args[6..12].copy_from_slice(&row(&history.heads));
    args[12..18].copy_from_slice(&row(&history.links));
    args[18] = through as u64;
    args[19..25].copy_from_slice(&rows[0]);
    args[25..31].copy_from_slice(&rows[1]);
    args[31..].copy_from_slice(&[
        0, begin as u64, begin as u64, (through - FULL_WINDOW_MARGIN) as u64,
        length, floor + 1
    ]);
    let mut output = [0; 27];
    // The ordinary bounded heap owns both mutable rows. The immutable
    // input, heads and links stay live through end-of-phase publication.
    let status = unsafe { mech_probe_prepared_phase(heap, args.as_ptr(), output.as_mut_ptr()) };
    assert_eq!((status.code, status.origin), (0, 0));
    assert_eq!(output[..6], args[6..12], "unexpected head write");
    assert_eq!(output[6..12], args[12..18], "unexpected link write");
    assert_eq!(output[12], through as u64, "unexpected refill");
    output
}

fn verify_tally(
    data: &[u8], begin: usize, finish: usize, tokens: &[u64], frequencies: &[u32],
    observations: u64, lengths: &[u8; 259],
) {
    let mut counts = [0u32; 320];
    let mut position = begin;
    let mut seen = 0u64;
    let mut literals = |from: usize, to: usize, counts: &mut [u32;320]| {
        for &byte in &data[from..to] {
            counts[byte as usize] += 1;
        }
        seen += (to - from) as u64;
    };
    for &word in tokens {
        let at = begin + (word >> 25) as usize;
        let width = (word & 511) as usize;
        let distance = ((word >> 9) & 32767) as usize;
        assert!((1..32768).contains(&distance) && (3..=258).contains(&width));
        literals(position, at, &mut counts);
        let offset = distance - 1;
        let slot = if offset < 4 {
            offset
        } else {
            let log = offset.ilog2() as usize;
            log * 2 + ((offset >> (log - 1)) & 1)
        };
        counts[257 + lengths[width] as usize] += 1;
        counts[288 + slot] += 1;
        position = at + width;
    }
    literals(position, finish, &mut counts);
    assert_eq!(observations, seen + tokens.len() as u64);
    assert_eq!(frequencies, counts);
}

""" + code[b:]
code = code.replace("    let mut selected = Vec::with_capacity(PAGE / 3);",
"""    let budget = ManagedMemoryBudget::new(8 * 1024 * 1024);""")
code = code.replace("        selected.clear();\n", """        let mut storage = OwnerStorage::default();
        let mut heap = Heap::try_with_owner_storage_and_budget(&mut storage, &budget).unwrap();
        let tcap = (PAGE / 3 + 1) as u64;
        let rows = [alloc_row(&mut heap, tcap, 8, 0), alloc_row(&mut heap, 320, 4, 320)];
        let mut returned = [0u64; 27];
""")
code = code.replace("selected_tokens(data, &oracle.links, begin, through, floor, &mut selected);",
    "returned = selected_tokens(&mut heap, &oracle, data, begin, through, floor, rows);")
x = code.index("        let expected = &prior.tokens[..size];")
y = code.index("\n    }\n    (total_pages",x)
code = code[:x] + """        assert!(returned[14] <= tcap && returned[20] == 320);
        assert!(returned[13] != 0 && returned[19] != 0);
        let finish = returned[26] as usize;
        assert!((through-FULL_WINDOW_MARGIN..through).contains(&finish));
        // This scope owns the returned rows and keeps the heap alive.
        let tokens = unsafe { std::slice::from_raw_parts(returned[13] as *const u64, returned[14] as usize) };
        let tally = unsafe { std::slice::from_raw_parts(returned[19] as *const u32, returned[20] as usize) };
        verify_tally(data, begin, finish, tokens, tally, returned[25], &prior.lengths);
        let count = |words: &[u64]| words.iter().take_while(|&&token|
            (token >> 25) as usize + (token & 511) as usize <= PAGE - FULL_WINDOW_MARGIN).count();
        let expected = &prior.tokens[..size];
        let complete = count(expected);
        let actual = count(tokens);
        if tokens[..actual] != expected[..complete] {
            let index = tokens.iter().zip(expected).position(|(a,b)| a != b);
            panic!("page {page}, floor {floor}, first mismatch {index:?}, {actual} actual {complete} expected");
        }
        compared += complete;
        drop(heap);
        assert_eq!(budget.used_bytes(), 0);""" + code[y:]
(out / "check.rs").write_text(code)
deps = root / "runtime-carry" / "target" / "release" / "deps"
def lib(name):
    [p] = deps.glob(f"lib{name}-*.rlib")
    return p
args = ["rustc","+nightly-2026-03-03","--edition=2024","-Awarnings","-O",
    "-L",f"dependency={deps}","--extern",f"mech_core={lib('mech_core')}",
    "--extern",f"mech_gpu={lib('mech_gpu')}","-l","iconv","-l","resolv",
    "-C","link-arg=diagnostic.o","-C","link-arg=../compiled-fill-transfer/kernels.o",
    "check.rs","-o","check"]
(out / "replay.command").write_text(shlex.join(args) + "\n")
with (out/"check-build.log").open("wb") as f:
    result = subprocess.run(args, cwd=out, stdout=f, stderr=subprocess.STDOUT)
if result.returncode:
    print((out/"check-build.log").read_text()[-3200:])
    sys.exit(result.returncode)
print({k:metadata[k] for k in ["symbol","code_bytes","stack_bytes","input_words","output_words"]})
