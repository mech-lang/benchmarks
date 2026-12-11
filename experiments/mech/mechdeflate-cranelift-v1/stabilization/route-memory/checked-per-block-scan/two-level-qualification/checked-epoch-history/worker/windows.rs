//! Run the existing three producers with per-call scratch and a fixed page ring.
//! This stage measures data equivalence independently of consumer lowering.
use mech_core::{ManagedMemoryBudget, ManagedMemoryReservation};
use std::{
    alloc::{Layout, alloc_zeroed},
    ptr::{self, NonNull},
    sync::{
        Condvar, Mutex,
        atomic::{AtomicBool, AtomicUsize, Ordering},
    },
    thread,
};

const WINDOW: usize = 32768;
pub const CHUNK: usize = 16384;
const ROW: usize = 98304;
pub const EXTENT: usize = 258;
// The ordinary parser already uses this size boundary for its large route.
const LARGE_ROUTE_BOUNDARY: usize = 1 << 20;
const STRIPE_PAGES: usize = 8;
const LEAD_PAGES: usize = 48;
const HEAD_META: usize = CHUNK + (ROW + 2 * CHUNK) / 4;
const PACKET_FLOOR: usize = HEAD_META + 1;
const PACKET_INDEX: usize = PACKET_FLOOR + 1;
const PACKET_DATA: usize = PACKET_INDEX + CHUNK / 4;
pub const PAGE_WORDS: usize = PACKET_DATA + 16384;
const TOKENS_PER_PACKET: usize = 8;
const PACKET_FLAG: u64 = 1 << 61;
const MAX_HEAD_PATCHES: usize = ROW / 8;
const HEAD_MARKER: u64 = 0x8000_8000_8000_8000;

type Kernel = unsafe extern "C" fn(usize, usize, usize, usize, usize);

const WORKERS: usize = 3;
const SCRATCH_WORDS: usize = ROW / 2 + CHUNK;
const STORAGE_WORDS: usize = LEAD_PAGES * PAGE_WORDS + WORKERS * SCRATCH_WORDS;
const WORKER_STACK: usize = 64 * 1024;
const ROW_BACKING: usize = STORAGE_WORDS * size_of::<u64>();
pub const BACKING: u64 = (ROW_BACKING + WORKERS * WORKER_STACK) as u64;
const _: () = assert!(LEAD_PAGES % (WORKERS * STRIPE_PAGES) == 0 && ROW % 4 == 0);

struct Storage {
    words: Box<[u64]>,
    _claim: ManagedMemoryReservation,
}

impl Storage {
    fn new(budget: &ManagedMemoryBudget) -> Option<Self> {
        let claim = budget.reserve_capacity(BACKING).ok()?;
        let layout = Layout::array::<u64>(STORAGE_WORDS).ok()?;
        // SAFETY: a nonempty, checked array layout. All zeros are valid u64
        // words. The box owns exactly that allocation until storage drops.
        let raw = NonNull::new(unsafe { alloc_zeroed(layout) })?.cast::<u64>();
        let slice = ptr::slice_from_raw_parts_mut(raw.as_ptr(), STORAGE_WORDS);
        let words = unsafe { Box::from_raw(slice) };
        Some(Self {
            words,
            _claim: claim,
        })
    }
}

struct Slot<'a> {
    page: Option<usize>,
    words: &'a mut [u64],
}
struct Shared<'a> {
    slots: [Mutex<Slot<'a>>; LEAD_PAGES],
    frontier: AtomicUsize,
    end: usize,
    closed: AtomicBool,
    advance: Mutex<()>,
    changed: Condvar,
}

impl Shared<'_> {
    // One consumer advances monotonically. Publish and wake while sharing
    // the wait mutex so neither retirement nor shutdown can be lost.
    fn publish(&self, page: Option<usize>) {
        let _guard = self.advance.lock().unwrap_or_else(|e| e.into_inner());
        if let Some(page) = page {
            self.frontier.store(page, Ordering::Release);
        } else {
            self.closed.store(true, Ordering::Release);
        }
        self.changed.notify_all();
    }

    fn ready(&self, page: usize) -> Option<usize> {
        let allowed = || page < self.frontier.load(Ordering::Acquire) + LEAD_PAGES;
        if !allowed() {
            let lock = self.advance.lock().ok()?;
            let _guard = self
                .changed
                .wait_while(lock, |_| !self.closed.load(Ordering::Acquire) && !allowed())
                .ok()?;
        }
        (!self.closed.load(Ordering::Acquire)).then(|| self.frontier.load(Ordering::Acquire))
    }
}
pub struct Consumer<'s, 'a> {
    shared: &'s Shared<'a>,
    input: &'s [u8],
}

impl Consumer<'_, '_> {
    /// A borrow cannot escape this callback or overlap the next retirement.
    /// Missing or late pages take the ordinary scan. No producer can take
    /// an exclusive loan of these words until the callback returns.
    pub fn with_page<R>(
        &mut self,
        input: &[u8],
        page: usize,
        use_page: impl FnOnce(&[u64]) -> R,
    ) -> Option<R> {
        if !ptr::eq(input, self.input) || page < 2 || page >= self.shared.end {
            return None;
        }
        let shared = self.shared;
        let previous = shared.frontier.load(Ordering::Relaxed);
        if page < previous {
            return None;
        }
        if page > previous {
            shared.publish(Some(page));
        }
        let slot = shared.slots[page % LEAD_PAGES].try_lock().ok()?;
        if slot.page != Some(page) {
            return None;
        }
        Some(use_page(slot.words))
    }
}

struct Close<'s, 'a>(&'s Shared<'a>);
impl Drop for Close<'_, '_> {
    fn drop(&mut self) {
        self.0.publish(None);
    }
}

#[derive(Clone, Copy)]
pub struct Kernels {
    refill: Kernel,
    rebase: Kernel,
    scan: Kernel,
}
impl Kernels {
    /// # Safety
    /// Supply the three matching, verified callbacks in refill, rebase,
    /// query order. None may retain or export a pointer from its packet.
    pub unsafe fn new(refill: Kernel, rebase: Kernel, scan: Kernel) -> Self {
        Self {
            refill,
            rebase,
            scan,
        }
    }
}

/// An unavailable optional reservation or failed spawn declines before
/// entering the consumer. Once entered, the consumer runs exactly once.
/// Normal return, early refusal and unwind all close the workers first.
pub fn with_windows<R>(
    data: &[u8],
    budget: &ManagedMemoryBudget,
    kernels: Kernels,
    consume: impl FnOnce(&mut Consumer<'_, '_>) -> R,
) -> Option<R> {
    if data.len() <= LARGE_ROUTE_BOUNDARY {
        return None;
    }
    let end = (data.len() - EXTENT) / CHUNK;
    let mut storage = Storage::new(budget)?;
    let (pages, scratch) = storage.words.split_at_mut(LEAD_PAGES * PAGE_WORDS);
    let mut pages = pages.chunks_exact_mut(PAGE_WORDS);
    let shared = Shared {
        slots: std::array::from_fn(|_| {
            Mutex::new(Slot {
                page: None,
                words: pages.next().unwrap(),
            })
        }),
        frontier: AtomicUsize::new(0),
        end,
        closed: AtomicBool::new(false),
        advance: Mutex::new(()),
        changed: Condvar::new(),
    };
    thread::scope(|scope| {
        let shared = &shared;
        let close = Close(shared);
        let mut joins: [Option<thread::ScopedJoinHandle<'_, ()>>; WORKERS] =
            std::array::from_fn(|_| None);
        for (worker, words) in scratch.chunks_exact_mut(SCRATCH_WORDS).enumerate() {
            let task = move || produce(data, worker, shared, kernels, words);
            // If spawn fails, Close runs before the scope joins earlier workers.
            joins[worker] = Some(
                thread::Builder::new()
                    .stack_size(WORKER_STACK)
                    .spawn_scoped(scope, task)
                    .ok()?,
            );
        }
        let answer = consume(&mut Consumer {
            shared,
            input: data,
        });
        drop(close);
        for handle in joins.into_iter().flatten() {
            if let Err(error) = handle.join() {
                std::panic::resume_unwind(error);
            }
        }
        Some(answer)
    })
}

fn estimate(data: &[u8], start: usize) -> u64 {
    let mut used = [false; 256];
    for &value in &data[start..start + 4096] {
        used[value as usize] = true;
    }
    match used.iter().filter(|&&seen| seen).count() {
        0..=5 => 8,
        6..=7 => 7,
        8..=9 => 6,
        10..=15 => 5,
        16..=44 => 4,
        45..=79 => 3,
        _ => 2,
    }
}

fn prepare_heads(heads: &[u16], begin: usize, page: &mut [u64]) {
    let values = unsafe { page.as_mut_ptr().add(CHUNK) };
    let indices = unsafe { values.add(MAX_HEAD_PATCHES).cast::<u16>() };
    // A head written during this bank has bit 15 set. For the second
    // bank in an epoch it also has bit 14 set.
    let first_bank = if begin & CHUNK == 0 { HEAD_MARKER } else { 0 };
    let mut count = 0;
    for index in 0..ROW / 4 {
        let block = unsafe { ptr::read_unaligned(heads.as_ptr().add(index * 4).cast::<u64>()) };
        if block & ((block << 1) | first_bank) & HEAD_MARKER == 0 {
            continue;
        }
        if count == MAX_HEAD_PATCHES {
            unsafe { ptr::copy_nonoverlapping(heads.as_ptr(), values.cast::<u16>(), ROW) };
            page[HEAD_META] = u64::MAX;
            return;
        }
        unsafe {
            values.add(count).write(block);
            indices.add(count).write(index as u16);
        }
        count += 1;
    }
    page[HEAD_META] = count as u64;
}

fn annotate_literal_spans(records: &mut [u64]) {
    const PRESENT: u64 = 1 << 63;
    const SPAN: u64 = 1 << 62;
    const DISTANCE: u64 = 0x7fff << 41;
    let mut length = 0;
    for record in records.iter_mut().rev() {
        // A primary miss has an unused distance field and a minimum
        // equal to the immutable primary floor for this page.
        if *record & (PRESENT | DISTANCE) == PRESENT {
            length += 1;
            if length > 1 {
                *record |= SPAN | (length << 41);
            }
        } else {
            length = 0;
        }
    }
}

fn record_symbol(
    symbol: usize,
    counts: &mut [u16; 320],
    touched: &mut [u16; 320],
    used: &mut usize,
) {
    if counts[symbol] == 0 {
        touched[*used] = symbol as u16;
        *used += 1;
    }
    counts[symbol] += 1;
}

fn prepare_packets(
    page: &mut [u64],
    input: &[u8],
    tokens: &[u64],
    length_slots: &[u8; 259],
    floor: u64,
) {
    page[PACKET_FLOOR] = floor;
    let (records, suffix) = page.split_at_mut(PACKET_INDEX);
    let (index_words, payload) = suffix.split_at_mut(CHUNK / 4);
    let index =
        unsafe { core::slice::from_raw_parts_mut(index_words.as_mut_ptr().cast::<u16>(), CHUNK) };
    let mut counts = [0u16; 320];
    let mut touched = [0u16; 320];
    let mut position = 0;
    let mut cursor = 0;
    for group in tokens.chunks(TOKENS_PER_PACKET) {
        let last = group[group.len() - 1];
        let end = (last >> 25) as usize + (last & 511) as usize;
        // The 258-byte margin keeps every lazy comparison in the same
        // fully indexed range for both the producer and the encoder.
        if group.len() < 4 || end > CHUNK - EXTENT {
            break;
        }
        let start = position;
        let mut observations = group.len();
        let mut used = 0;
        for &token in group {
            let at = (token >> 25) as usize;
            let length = (token & 511) as usize;
            let last_distance = ((token >> 9) & 0x7fff) as usize - 1;
            for &byte in &input[position..at] {
                record_symbol(byte as usize, &mut counts, &mut touched, &mut used);
            }
            observations += at - position;
            record_symbol(
                257 + length_slots[length] as usize,
                &mut counts,
                &mut touched,
                &mut used,
            );
            let offset_slot = if last_distance < 4 {
                last_distance
            } else {
                let high = last_distance.ilog2();
                (high as usize * 2) | ((last_distance >> (high - 1)) & 1)
            };
            record_symbol(288 + offset_slot, &mut counts, &mut touched, &mut used);
            position = at + length;
        }
        let words = 1 + group.len() + used.div_ceil(2);
        let output = &mut payload[cursor..cursor + words];
        output[0] = end as u64
            | ((group.len() as u64) << 16)
            | ((observations as u64) << 32)
            | ((used as u64) << 48);
        output[1..1 + group.len()].copy_from_slice(group);
        let updates = &mut output[1 + group.len()..];
        for (word, slots) in updates.iter_mut().zip(touched[..used].chunks(2)) {
            let mut packed = 0;
            for (half, &symbol) in slots.iter().enumerate() {
                let amount = core::mem::take(&mut counts[symbol as usize]);
                packed |= ((symbol as u64) | ((amount as u64) << 9)) << (half * 32);
            }
            *word = packed;
        }
        index[start] = (cursor + 1) as u16;
        debug_assert_ne!(records[start] & (1 << 63), 0);
        records[start] |= PACKET_FLAG;
        cursor += words;
    }
}

fn produce(data: &[u8], worker: usize, shared: &Shared<'_>, kernels: Kernels, words: &mut [u64]) {
    let raw = data.as_ptr() as usize;
    let (tables, tokens) = words.split_at_mut(ROW / 2);
    // SAFETY: two disjoint contiguous u16 rows exactly cover the u64
    // table backing, which is exclusively lent to this worker.
    let rows =
        unsafe { std::slice::from_raw_parts_mut(tables.as_mut_ptr().cast::<u16>(), 2 * ROW) };
    let (heads, history) = rows.split_at_mut(ROW);
    let mut counts = [0u32; 320];
    const EDGES: [usize; 29] = [
        3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115,
        131, 163, 195, 227, 258,
    ];
    let mut slots_for_length = [0u8; 259];
    for (symbol, &first) in EDGES.iter().enumerate() {
        let end = EDGES.get(symbol + 1).copied().unwrap_or(259);
        slots_for_length[first..end].fill(symbol as u8);
    }

    let first_page = 2 + worker * STRIPE_PAGES;
    for start in (first_page..shared.end).step_by(WORKERS * STRIPE_PAGES) {
        let end = (start + STRIPE_PAGES).min(shared.end);
        if shared.closed.load(Ordering::Acquire) {
            return;
        }
        if end <= shared.frontier.load(Ordering::Acquire) {
            continue;
        }
        let left = start * CHUNK - WINDOW;
        let mut indexed = left;
        heads.fill(0);
        history.fill(0);
        let heads = heads.as_mut_ptr() as usize;
        let links = history.as_mut_ptr() as usize;

        for index in start..end {
            let Some(frontier) = shared.ready(index) else {
                return;
            };
            let begin = index * CHUNK;
            let through = begin + CHUNK;
            for at in (indexed..through).step_by(CHUNK) {
                unsafe {
                    if at != left && at % WINDOW == 0 {
                        (kernels.rebase)(heads, ROW * 2, 0, 0, 0);
                    }
                    (kernels.refill)(raw, heads, links, at, CHUNK);
                }
            }
            indexed = through;
            if index < frontier {
                continue;
            }

            counts.fill(0);
            let Ok(mut slot) = shared.slots[index % LEAD_PAGES].lock() else {
                return;
            };
            slot.page = None;
            let records = &mut *slot.words;
            records.fill(0);
            let floor = estimate(data, begin);
            let args = &mut [
                begin as u64,
                (through - 1) as u64,
                through as u64,
                begin as u64,
                floor,
                CHUNK as u64,
                slots_for_length.as_ptr() as u64,
                0,
                0,
                0,
                0,
                0,
                0,
                records.as_mut_ptr() as u64,
            ];
            unsafe {
                (kernels.scan)(
                    raw,
                    links,
                    counts.as_mut_ptr() as usize,
                    tokens.as_mut_ptr() as usize,
                    args.as_mut_ptr() as usize,
                );
            }
            annotate_literal_spans(&mut records[..CHUNK]);
            prepare_packets(
                records,
                &data[begin..through],
                &tokens[..args[8] as usize],
                &slots_for_length,
                floor,
            );
            let long = begin & 65535;
            let short = 65536 + (begin & 32767);
            // The preceding epoch makes the producer's row agree with
            // the serial fill. Only blocks changed by this refill are
            // needed when the consumer applies a sparse patch.
            let head_row = unsafe { core::slice::from_raw_parts(heads as *const u16, ROW) };
            prepare_heads(head_row, begin, records);
            unsafe {
                let snapshot = records.as_mut_ptr().add(CHUNK).cast::<u16>();
                ptr::copy_nonoverlapping((links as *const u16).add(long), snapshot.add(ROW), CHUNK);
                ptr::copy_nonoverlapping(
                    (links as *const u16).add(short),
                    snapshot.add(ROW + CHUNK),
                    CHUNK,
                );
            }
            slot.page = Some(index);
        }
    }
}

pub mod read;
