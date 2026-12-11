use mech_gpu::native_artifact::compact_runtime::{
    Heap, NativeStatus, Owner, OwnerStorage, View, mech_compact_allocate,
};
use crate::prepared_match_packets::{self, PageView, Scan, State};
use mech_core::{ManagedMemoryBudget, ManagedMemoryReservation};
use std::{
    alloc::{Layout, alloc_zeroed},
    cell::Cell,
    ffi::c_void,
    ptr::{self, NonNull},
    slice,
    sync::{
        Condvar, Mutex,
        atomic::{AtomicBool, AtomicU64, AtomicUsize, Ordering},
    },
    thread,
};

const WINDOW: usize = 32768;
const CHUNK: usize = 16384;
const ROW: usize = 98304;
const INPUT_RESERVE: usize = 4;
const LARGE_ROUTE_BOUNDARY: usize = 1 << 20;
const STRIPE_PAGES: usize = 8;
const LEAD_PAGES: usize = 48;
const PAGE_WORDS: usize = prepared_match_packets::WORDS;
const WORKERS: usize = 3;
const SCRATCH_WORDS: usize = ROW / 2;
const STORAGE_WORDS: usize = LEAD_PAGES * PAGE_WORDS + WORKERS * SCRATCH_WORDS;
const WORKER_STACK: usize = 64 * 1024;
const BACKING: u64 = (STORAGE_WORDS * size_of::<u64>() + WORKERS * WORKER_STACK) as u64;
const _: () = assert!(LEAD_PAGES % (WORKERS * STRIPE_PAGES) == 0 && ROW % 4 == 0);

type Fill = unsafe extern "C" fn(*mut c_void, *const u64, *mut u64) -> NativeStatus;


// Only the calling thread observes the heap token and reader pointer. The
// scope restores any previous activation before the reader borrow ends.
thread_local! {
    static ACTIVE: Cell<(*mut c_void, *mut c_void)> = const {
        Cell::new((ptr::null_mut(), ptr::null_mut()))
    };
}

struct Activation((*mut c_void, *mut c_void));
impl Drop for Activation {
    fn drop(&mut self) {
        ACTIVE.with(|active| active.set(self.0));
    }
}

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
    last_floor: AtomicU64,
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
struct Consumer<'s, 'a> {
    shared: &'s Shared<'a>,
    input: &'s [u8],
    hits: u64,
    tokens: u64,
    calls: u64,
    current: Option<std::sync::MutexGuard<'s, Slot<'a>>>,
}

impl<'s,'a> Consumer<'s,'a> {
    fn pin(&mut self, page: usize, floor: u64) -> Option<*const u64> {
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

struct Close<'s, 'a>(&'s Shared<'a>);
impl Drop for Close<'_, '_> {
    fn drop(&mut self) {
        self.0.publish(None);
    }
}

/// An unavailable optional reservation or failed spawn declines before
/// entering the consumer. Once entered, the consumer runs exactly once.
/// Normal return, early refusal and unwind all close the workers first.
fn with_windows<R>(
    data: &[u8],
    budget: &ManagedMemoryBudget,
    refill: Fill,
    consume: impl FnOnce(&mut Consumer<'_, '_>) -> R,
) -> Option<R> {
    if data.len() <= LARGE_ROUTE_BOUNDARY {
        return None;
    }
    let end = (data.len() - INPUT_RESERVE) / CHUNK;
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
        last_floor: AtomicU64::new(0),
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
            let budget = budget.clone();
            let task = move || produce(data, worker, shared, refill, words, &budget);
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
            hits: 0,
            tokens: 0,
            calls: 0,
            current: None,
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

fn produce(data: &[u8], worker: usize, shared: &Shared<'_>, refill: Fill, words: &mut [u64], budget: &ManagedMemoryBudget) {
    let (heads, links) = {
        // SAFETY: these two exclusive U16 rows exactly cover the worker's
        // initialized word scratch allocation.
        let rows = unsafe { slice::from_raw_parts_mut(words.as_mut_ptr().cast::<u16>(), 2 * ROW) };
        rows.split_at_mut(ROW)
    };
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
        links.fill(0);

        for index in start..end {
            let Some(frontier) = shared.ready(index) else {
                return;
            };
            let begin = index * CHUNK;
            let through = begin + CHUNK;
            for at in (indexed..through).step_by(CHUNK) {
                if at != left && at % WINDOW == 0 {
                    for head in heads.iter_mut() {
                        *head = head.saturating_sub(WINDOW as u16);
                    }
                }
                let args = [
                    at,
                    at + CHUNK,
                    heads.as_mut_ptr() as usize,
                    ROW,
                    1,
                    ROW,
                    links.as_mut_ptr() as usize,
                    ROW,
                    1,
                    ROW,
                    data.as_ptr() as usize,
                    data.len(),
                    1,
                    data.len(),
                    0,
                    0,
                    ROW,
                    ROW,
                ];
                let mut out = 0u64;
                // SAFETY: the selected leaf needs only this packet and the
                // supplied slices. It has no heap effects and cannot retain
                // a pointer. The complete page reserves four lookahead bytes.
                let status = unsafe { refill(ptr::null_mut(), args.as_ptr().cast(), &mut out) };
                if status.status != 0 {
                    return;
                }
            }
            indexed = through;
            if index < frontier {
                continue;
            }
            let Ok(mut slot) = shared.slots[index % LEAD_PAGES].lock() else {
                return;
            };
            slot.page = None;
            let page = &mut *slot.words;
            let observed = shared.last_floor.load(Ordering::Relaxed);
            let from = (observed >> 7) as usize;
            let floor = if observed != 0 && from <= index && index - from < LEAD_PAGES {
                observed & 127
            } else {
                phase_floor(&data[begin..through])
            };
            if prepare_page(data, heads, links, begin, through, floor, budget, page).is_some() {
                slot.page = Some(index);
            }
        }
    }
}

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
    floor: u64, budget: &ManagedMemoryBudget, page: &mut [u64],
) -> Option<()> {
    let input = &data[begin..through];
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
    let next = reader.current.as_ref().and_then(|page| {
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
    if (1..=65).contains(&floor) {
        reader.shared.last_floor.store((page as u64) << 7 | floor, Ordering::Relaxed);
    }
    reader.pin(page,floor).map_or(0, |p| p.addr())
}
