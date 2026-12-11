#[path = "../prepared-match-packets.rs"]
mod prepared_match_packets;
use std::mem::MaybeUninit;
use prepared_match_packets::{PageView, Scan, State};

#[path = "../worker-epoch/serial.rs"]
mod serial;

use mech_core::ManagedMemoryBudget;
use mech_gpu::native_artifact::compact_runtime::{Heap, OwnerStorage, View, mech_compact_allocate};
use std::{env, fs, path::Path, time::Instant};

const PAGE: usize = 16384;
const ROW: usize = 98304;
const LOOKAHEAD: usize = 258;

#[repr(C)]
struct Status {
    code: u64,
    origin: u64,
}
unsafe extern "C" {
    fn mech_probe_prepared_phase(heap: *mut Heap<'_>, input: *const u64, output: *mut u64) -> Status;
    fn window_scan(data: usize, links: usize, counts: usize, words: usize, args: usize);
}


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

struct Prior {
    counts: [u32; 320],
    lengths: [u8; 259],
    records: Box<[u64]>,
    tokens: Box<[u64]>,
}
impl Prior {
    fn new() -> Self {
        let edges = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51,
            59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
        let mut lengths = [0; 259];
        for (symbol, &first) in edges.iter().enumerate() {
            let stop = edges.get(symbol + 1).copied().unwrap_or(lengths.len());
            lengths[first..stop].fill(symbol as u8);
        }
        Self {
            counts: [0; 320], lengths, records: vec![0; PAGE].into_boxed_slice(),
            tokens: vec![0; PAGE].into_boxed_slice(),
        }
    }

    fn scan(&mut self, data: &[u8], links: &[u16], begin: usize, end: usize, floor: u64) -> usize {
        self.counts.fill(0);
        self.records.fill(0);
        let mut args = [
            begin as u64, (end - 1) as u64, end as u64, begin as u64, floor, PAGE as u64,
            self.lengths.as_ptr() as u64, 0, 0, 0, 0, 0, 0, self.records.as_mut_ptr() as u64,
        ];
        // The pinned earlier producer gets the same complete page and fixed row
        // sizes recorded by its worker harness.
        unsafe {
            window_scan(data.as_ptr() as usize, links.as_ptr() as usize,
                self.counts.as_mut_ptr() as usize, self.tokens.as_mut_ptr() as usize,
                args.as_mut_ptr() as usize);
        }
        args[8] as usize
    }
}

fn check(data: &[u8]) -> (usize, usize, u128, u128) {
    let mut oracle = serial::History::new();
    let total_pages = (data.len() - LOOKAHEAD) / PAGE;
    let budget = ManagedMemoryBudget::new(8 * 1024 * 1024);
    let mut prior = Prior::new();
    let mut compared = 0;
    let mut packets = vec![0; prepared_match_packets::WORDS];
    let mut destination = vec![MaybeUninit::new(0u64); PAGE/3 + 1];
    let mut combined = 0;
    let mut taken = 0;
    let mut declined = 0;
    let mut checks = 0;
    let mut selected_elapsed = 0;
    let mut prior_elapsed = 0;
    oracle.fill(data, 0);
    oracle.fill(data, PAGE);
    for page in 2..total_pages {
        let begin = page * PAGE;
        let through = begin + PAGE;
        let floor = estimate(data, begin);
        oracle.fill(data, begin);
        let mut storage = OwnerStorage::default();
        let mut heap = Heap::try_with_owner_storage_and_budget(&mut storage, &budget).unwrap();
        let tcap = (PAGE / 3 + 1) as u64;
        let rows = [alloc_row(&mut heap, tcap, 8, 0), alloc_row(&mut heap, 320, 4, 320)];
        let mut returned = [0u64; 27];
        let mut a = 0;
        let mut b = 0;
        let mut select = || {
            let start = Instant::now();
            returned = selected_tokens(&mut heap, &oracle, data, begin, through, floor, rows);
            a = start.elapsed().as_nanos();
        };
        let mut previous = || {
            let start = Instant::now();
            let size = prior.scan(data, &oracle.links, begin, through, floor);
            b = start.elapsed().as_nanos();
            size
        };
        let size = if page % 2 == 0 {
            select();
            previous()
        } else {
            let size = previous();
            select();
            size
        };
        selected_elapsed += a;
        prior_elapsed += b;
        assert!(returned[14] <= tcap && returned[20] == 320);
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
        let pages = prepared_match_packets::prepare(
            &mut packets, &data[begin..through], tokens, floor + 1
        ).unwrap();
        let scan = Scan {
            begin: begin - PAGE,
            stop: through - FULL_WINDOW_MARGIN + 1,
            indexed_through: through,
            floor: floor + 1,
        };
        let view = PageView::at(&packets, begin, &scan).unwrap();
        let mut counts = [0u32;320];
        let state = State { position: begin, tokens: 2, observations: 17 };
        destination[0].write(0x12345678);
        destination[1].write(0xabcdef);
        let result = view.consume(&scan, state, &mut destination, &mut counts);
        if let Some(result) = result {
            let n = result.tokens - state.tokens;
            assert!(n >= 4 && n <= complete);
            let introduced = &destination[2..result.tokens];
            let relative = (begin - scan.begin) as u64;
            for (actual, &want) in introduced.iter().zip(&tokens[..n]) {
                // Every introduced element is initialized by the group writer.
                assert_eq!(unsafe { actual.assume_init() }, want + (relative << 25));
            }
            verify_tally(data, begin, result.position, &tokens[..n], &counts,
                         result.observations - state.observations, &prior.lengths);
            assert!(pages > 0);
            assert_eq!(unsafe { destination[0].assume_init() }, 0x12345678);
            assert_eq!(unsafe { destination[1].assume_init() }, 0xabcdef);
            taken += n;
            combined += pages;
        } else {
            assert_eq!(pages, 0);
            declined += 1;
        }

        if page % 17 == 2 {
            // Narrow the actual caller capacities and phase boundaries. The
            // packet must decline before writing any token or frequency.
            let short = Scan { stop: begin + 1, ..scan };
            let mut unchanged = [MaybeUninit::new(23); 3];
            let mut profile = [7u32; 320];
            assert!(view.consume(&short, state, &mut unchanged, &mut profile).is_none());
            assert!(view.consume(&scan, state, &mut unchanged, &mut profile).is_none());
            assert_eq!(profile, [7;320]);
            assert!(unchanged.into_iter().all(|v| unsafe { v.assume_init() } == 23));
            let wrong = Scan { floor: scan.floor + 1, ..scan };
            assert!(PageView::at(&packets, begin, &wrong).is_none());
            let stale = Scan { indexed_through: scan.indexed_through + PAGE, ..scan };
            assert!(PageView::at(&packets, begin, &stale).is_none());
            checks += 4;
        }
        drop(heap);
        assert_eq!(budget.used_bytes(), 0);
    }
    eprintln!("applied {combined} groups and {taken} tokens; {declined} ordinary pages; {checks} boundary checks");
    (total_pages - 2, compared, selected_elapsed, prior_elapsed)
}

fn main() {
    println!("file\tpages\ttokens\tsource_ns\tprior_ns");
    for arg in env::args().skip(1) {
        let file = Path::new(&arg);
        let data = fs::read(file).unwrap();
        let (pages, tokens, source, prior) = check(&data);
        println!("{}\t{pages}\t{tokens}\t{source}\t{prior}", file.file_name().unwrap().to_str().unwrap());
    }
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
