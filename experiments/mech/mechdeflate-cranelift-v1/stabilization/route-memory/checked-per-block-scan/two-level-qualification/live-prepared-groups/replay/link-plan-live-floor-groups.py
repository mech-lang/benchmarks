
from pathlib import Path
import json
import shlex
import subprocess
import sys

root = Path(__file__).parent
out = root / "prepared-packets-live-floor"
template = Path(sys.argv[1])
reference = Path(sys.argv[2])
compiled = root/"native-source-phase"/"diagnostic.o"
kernel = root/"compiled-fill-transfer"/"kernels.o"
live = out/"diagnostic.o"
metadata = json.loads((out/"metadata.json").read_text())
assert metadata["symbol"] == "mech_compact_closed_v2"
assert metadata["input_words"] == 12 and metadata["output_words"] == 6
assert metadata["concrete_heap_context"]
body = template.read_text()
body = body[body.index("use super::"):body.index("fn prepare_heads(")]
body = body.replace("use super::{Heap, NativeStatus};",
"""use mech_gpu::native_artifact::compact_runtime::{
    Heap, NativeStatus, Owner, OwnerStorage, View, mech_compact_allocate,
};
use crate::prepared_match_packets::{self, PageView, Scan, State};""")
begin = body.index("const HEAD_META:")
end = body.index("const WORKERS:", begin)
body = body[:begin] + "const PAGE_WORDS: usize = prepared_match_packets::WORDS;\n" + body[end:]
begin = body.index("// The generated fill's selected")
end = body.index("const BACKING:",begin)
body = body[:begin]+body[end:]
begin = body.index("fn patch_index(")
end = body.index("struct Storage",begin)
body = body[:begin]+body[end:]
body = body.replace("type Entry = unsafe extern \"C\" fn(*mut c_void, *const u64, *mut u64) -> NativeStatus;", "")
body = body.replace("    input: &'s [u8],\n", "    input: &'s [u8],\n    hits: u64,\n    tokens: u64,\n    calls: u64,\n")
body = body.replace("let task = move || produce(data, worker, shared, refill, words);",
"""let budget = budget.clone();
            let task = move || produce(data, worker, shared, refill, words, &budget);""")
body = body.replace("            input: data,\n","            input: data,\n            hits: 0,\n            tokens: 0,\n            calls: 0,\n")
old = template.read_text()
begin = old.index("fn produce(")
end = old.index("/// Invoke one checked root")
producer = old[begin:end]
producer = producer.replace(
    "refill: Fill, words: &mut [u64]) {",
    "refill: Fill, words: &mut [u64], budget: &ManagedMemoryBudget) {",
)
write = producer.index("            let page = &mut *slot.words;")
producer = producer[:write] + """            let page = &mut *slot.words;
            if prepare_page(data, heads, links, begin, through, budget, page).is_some() {
                slot.page = Some(index);
            }
        }
    }
}
"""
body += producer
body += """
unsafe extern "C" {
    fn mech_probe_prepared_phase(heap: *mut Heap<'_>, packet: *const u64, out: *mut u64) -> NativeStatus;
    fn mech_window_phase(heap: *mut c_void, packet: *const u64, out: *mut u64) -> NativeStatus;
}

fn row<T>(data: &[T]) -> View {
    let n = data.len() as u64;
    [data.as_ptr() as u64, n, n, 1, n, 0]
}

fn alloc(heap: &mut Heap<'_>, n: u64, size: u64, len: u64) -> Option<View> {
    let mut view = [0; 6];
    // The output is a separate six-word slot and the heap owns the allocation.
    let status = unsafe { mech_compact_allocate(heap, n, size, size, u64::from(len != 0), view.as_mut_ptr()) };
    if status != 0 {
        return None;
    }
    view[1] = len;
    view[4] = len;
    Some(view)
}

fn phase_floor(data: &[u8]) -> u64 {
    let mut used = [false; 256];
    for &byte in &data[..4096] {
        used[byte as usize] = true;
    }
    match used.iter().filter(|&&present| present).count() {
        0..=5 => 9,
        6..=7 => 8,
        8..=9 => 7,
        10..=15 => 6,
        16..=44 => 5,
        45..=79 => 4,
        _ => 3,
    }
}

fn prepare_page(
    data: &[u8], heads: &[u16], links: &[u16], begin: usize, through: usize,
    budget: &ManagedMemoryBudget, page: &mut [u64],
) -> Option<()> {
    let input = &data[begin..through];
    let floor = phase_floor(input);
    let mut storage = OwnerStorage::default();
    let mut heap = Heap::try_with_owner_storage_and_budget(&mut storage, budget).ok()?;
    let tokens = alloc(&mut heap, (CHUNK / 3 + 1) as u64, 8, 0)?;
    let tally = alloc(&mut heap, prepared_match_packets::ALPHABET as u64, 4,
                      prepared_match_packets::ALPHABET as u64)?;
    let mut packet = [0; 37];
    packet[..6].copy_from_slice(&row(data));
    packet[6..12].copy_from_slice(&row(heads));
    packet[12..18].copy_from_slice(&row(links));
    packet[18] = through as u64;
    packet[19..25].copy_from_slice(&tokens);
    packet[25..31].copy_from_slice(&tally);
    let limit = (through - prepared_match_packets::GUARD) as u64;
    packet[31..].copy_from_slice(&[0,begin as u64,begin as u64,limit,data.len() as u64,floor]);
    let mut out = [0u64; 27];
    // Verified frozen-plan phase and its exact native-layout packet.
    let status = unsafe { mech_probe_prepared_phase(&mut heap, packet.as_ptr(), out.as_mut_ptr()) };
    if status.status != 0 || out[..13] != packet[6..19] {
        return None;
    }
    let [ptr, len, capacity, rows, cols, owner]: View = out[13..19].try_into().ok()?;
    if ptr == 0 || owner == 0 || rows != 1 || len != cols || len > capacity || len > (CHUNK / 3 + 1) as u64 {
        return None;
    }
    // The exact same compiled phase returned this live initialized view;
    // it remains registered in the worker's heap through packet creation.
    let initialized = unsafe { slice::from_raw_parts(ptr as *const u64, len as usize) };
    prepared_match_packets::prepare(page, input, initialized, floor)?;
    Some(())
}

#[derive(Default, Clone, Copy)]
pub struct Stats {
    pub calls: u64,
    pub hits: u64,
    pub tokens: u64,
}

pub fn within<R>(
    data: &[u8], memory: &ManagedMemoryBudget, run: impl FnOnce() -> R,
) -> (R, Stats) {
    let mut once = Some(run);
    with_windows(data, memory, mech_window_phase, |reader| {
        let save = Activation(ACTIVE.with(|active| active.replace((
            ptr::null_mut(), ptr::from_mut(reader).cast()
        ))));
        let result = once.take().unwrap()();
        drop(save);
        (result, Stats { calls: reader.calls, hits: reader.hits, tokens: reader.tokens })
    })
    .unwrap_or_else(|| (once.take().unwrap()(), Stats::default()))
}

/// Used only by the pinned diagnostic source boundary. Native words come
/// from the live, typed frame of the same invocation.
#[unsafe(no_mangle)]
unsafe extern "C" fn mech_diagnostic_consume_grouped_matches(
    packet: *const u64, reply: *mut u64,
) -> u64 {
    let (_, reader) = ACTIVE.with(Cell::get);
    if reader.is_null() {
        return 0;
    }
    let reader = unsafe { &mut *reader.cast::<Consumer<'_, '_>>() };
    reader.calls += 1;
    let [data, data_len, through, position, begin, limit, floor,
         tokens, size, cap, token_owner, counts, count_len, count_cap, count_owner, observations]
        = unsafe { *packet.cast::<[u64; 16]>() };
    let data_len = data_len as usize;
    let cap = cap as usize;
    let count_len = count_len as usize;
    if data as usize != reader.input.as_ptr().addr()
        || data_len != reader.input.len()
        || count_len != prepared_match_packets::ALPHABET
        || count_cap < count_len as u64
        || cap < size as usize
        || cap > isize::MAX as usize / size_of::<u64>()
        || tokens == 0 || counts == 0
        || tokens as usize % align_of::<u64>() != 0
        || counts as usize % align_of::<u32>() != 0
        || token_owner == 0 || count_owner == 0 || token_owner == count_owner
        || through == 0
        || position >= through || position >= limit
    {
        return 0;
    }
    let end_tokens = tokens.checked_add((cap * size_of::<u64>()) as u64);
    let end_counts = counts.checked_add((count_len * size_of::<u32>()) as u64);
    let end_input = data.checked_add(data_len as u64);
    let (Some(end_tokens), Some(end_counts), Some(end_input)) = (end_tokens,end_counts,end_input) else {
        return 0;
    };
    let disjoint = |a, ae, b, be| ae <= b || be <= a;
    if !disjoint(tokens,end_tokens,counts,end_counts)
        || !disjoint(tokens,end_tokens,data,end_input)
        || !disjoint(counts,end_counts,data,end_input)
    {
        return 0;
    }
    // The boundary supplies real descriptors for these two current rows.
    // Only unique owners permit an in-place update.
    if unsafe { (*(token_owner as *const Owner)).references != 1
             || (*(count_owner as *const Owner)).references != 1 }
    {
        return 0;
    }
    let base = position as usize / CHUNK * CHUNK;
    let state = State { position:position as usize, tokens:size as usize, observations };
    let scan = Scan {
        begin:begin as usize, stop:limit as usize, indexed_through:through as usize, floor,
    };
    let next = reader.with_page(reader.input, base / CHUNK, |page| {
        let view = PageView::at(page, base, &scan)?;
        // Geometry, disjointness and owners have been checked. The token
        // capacity is writable but may have an uninitialized tail.
        let tokens = unsafe { slice::from_raw_parts_mut(
            tokens as *mut std::mem::MaybeUninit<u64>, cap) };
        let counts = unsafe { slice::from_raw_parts_mut(counts as *mut u32, count_len) };
        view.consume(&scan, state, tokens, counts)
    }).flatten();
    if let Some(next) = next {
        reader.hits += 1;
        reader.tokens += (next.tokens - state.tokens) as u64;
        let values = [next.position as u64,next.tokens as u64,next.observations];
        unsafe { ptr::copy_nonoverlapping(values.as_ptr(),reply,values.len()) };
        1
    } else {
        0
    }
}
"""

# Keep the selected page borrowed across this one source phase. This lets
# generated code check its compact index before preparing a call packet.
body=body.replace(
    "    calls: u64,\n}\n\nimpl Consumer<'_, '_> {",
    "    calls: u64,\n    current: Option<std::sync::MutexGuard<'s, Slot<'a>>>,\n}\n\nimpl<'s,'a> Consumer<'s,'a> {",
)
body=body.replace("            calls: 0,\n        });","            calls: 0,\n            current: None,\n        });")
a=body.index("    /// A borrow cannot escape")
b=body.index("struct Close",a)
body=body[:a]+"""    fn pin(&mut self, page: usize, floor: u64) -> Option<*const u64> {
        self.current.take();
        let shared: &'s Shared<'a> = self.shared;
        if page < 2 || page >= shared.end {
            return None;
        }
        let previous = shared.frontier.load(Ordering::Relaxed);
        if page < previous {
            return None;
        }
        if page > previous {
            shared.publish(Some(page));
        }
        let slot = shared.slots[page % LEAD_PAGES].try_lock().ok()?;
        if slot.page != Some(page) || slot.words[0] != floor || floor == 0 {
            return None;
        }
        let index = slot.words[1..].as_ptr();
        self.current = Some(slot);
        Some(index)
    }
}

"""+body[b:]
a=body.index("    let next = reader.with_page")
b=body.index("    if let Some(next) = next",a)
body=body[:a]+"""    let next = reader.current.as_ref().and_then(|page| {
        if page.page != Some(base / CHUNK) {
            return None;
        }
        let view = PageView::at(page.words, reader.input.get(base..base.checked_add(CHUNK)?)?, base, &scan)?;
        // Both live allocations are disjoint and uniquely owned at this site.
        let tokens = unsafe { slice::from_raw_parts_mut(
            tokens as *mut std::mem::MaybeUninit<u64>, cap) };
        let counts = unsafe { slice::from_raw_parts_mut(counts as *mut u32, count_len) };
        view.consume(&scan, state, tokens, counts)
    });
"""+body[b:]
body+="""

/// Called at the pinned phase initialization. The index remains readable
/// until the next phase initialization or the synchronous scope closes.
#[unsafe(no_mangle)]
unsafe extern "C" fn mech_diagnostic_pin_match_page(
    data: *const u8, length: usize, through: usize, position: usize, floor: u64,
) -> usize {
    let (_, reader) = ACTIVE.with(Cell::get);
    if reader.is_null() {
        return 0;
    }
    let reader = unsafe { &mut *reader.cast::<Consumer<'_, '_>>() };
    let page = position / CHUNK;
    if !ptr::eq(data, reader.input.as_ptr())
        || length != reader.input.len()
        || (page + 1).checked_mul(CHUNK) != Some(through)
    {
        reader.current.take();
        return 0;
    }
    reader.pin(page,floor).map_or(0, |p| p.addr())
}
"""


# Observe the ordinary phase's current floor. Speculation can use the latest
# live selection, and the consumer continues to require exact equality.
body = body.replace("atomic::{AtomicBool, AtomicUsize, Ordering}",
                    "atomic::{AtomicBool, AtomicU64, AtomicUsize, Ordering}")
body = body.replace("    frontier: AtomicUsize,\n", "    frontier: AtomicUsize,\n    last_floor: AtomicU64,\n")
body = body.replace("        frontier: AtomicUsize::new(0),\n",
                    "        frontier: AtomicUsize::new(0),\n        last_floor: AtomicU64::new(0),\n")
body = body.replace(
    "            if prepare_page(data, heads, links, begin, through, budget, page).is_some() {",
    """            let observed = shared.last_floor.load(Ordering::Relaxed);
            let from = (observed >> 7) as usize;
            let floor = if observed != 0 && from <= index && index - from < LEAD_PAGES {
                observed & 127
            } else {
                phase_floor(&data[begin..through])
            };
            if prepare_page(data, heads, links, begin, through, floor, budget, page).is_some() {""")
body = body.replace("    budget: &ManagedMemoryBudget, page: &mut [u64],\n",
                    "    floor: u64, budget: &ManagedMemoryBudget, page: &mut [u64],\n")
body = body.replace("    let floor = phase_floor(input);\n","")
body = body.replace(
    "    reader.pin(page,floor).map_or(0, |p| p.addr())",
    """    if (1..=65).contains(&floor) {
        reader.shared.last_floor.store((page as u64) << 7 | floor, Ordering::Relaxed);
    }
    reader.pin(page,floor).map_or(0, |p| p.addr())""")

(out/"windows.rs").write_text(body)
src = Path(sys.argv[3]).read_text().replace("../prepared-match-packets.rs","../prepared-match-suffix.rs")
(out/"driver.rs").write_text(src)
deps = root/"runtime-carry"/"target"/"release"/"deps"
def lib(name):
    [r] = deps.glob(f"lib{name}-*.rlib")
    return r
allocator=root/"runtime-carry"/"allocator.o"
args=["rustc","+nightly-2026-03-03","--edition=2024","-O",
      "-L",f"dependency={deps}","--extern",f"mech_core={lib('mech_core')}",
      "--extern",f"mech_gpu={lib('mech_gpu')}","-l","iconv","-l","resolv",
      *[f"-Clink-arg={f}" for f in (allocator,live,compiled,kernel,reference/"encoder.o",
         reference/"libdeflate-alloc.o",reference/"libdeflate-arm.o")],
      "driver.rs","-o","driver"]
(out/"link.command").write_text(shlex.join(args)+"\n")
with (out/"link.log").open("wb") as f:
    r=subprocess.run(args,cwd=out,stdout=f,stderr=subprocess.STDOUT)
if r.returncode:
    print((out/"link.log").read_text()[-4000:])
    sys.exit(r.returncode)
