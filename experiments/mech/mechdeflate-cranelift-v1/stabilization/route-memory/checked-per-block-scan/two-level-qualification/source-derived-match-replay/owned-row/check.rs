
#[path = "../serial.rs"]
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
    fn mech_compact_closed_v2(heap: *mut Heap<'_>, input: *const u64, output: *mut u64) -> Status;
    fn window_scan(data: usize, links: usize, counts: usize, words: usize, args: usize);
}


fn selected_tokens(
    heap: &mut Heap<'_>, tokens: View, data: &[u8], links: &[u16], through: usize, floor: u64,
) -> (View, usize) {
    assert_eq!(links.len(), ROW);
    let length = data.len() as u64;
    let row = ROW as u64;
    let mut args = [0; 20];
    args[..6].copy_from_slice(&[data.as_ptr() as u64, length, length, 1, length, 0]);
    args[6..12].copy_from_slice(&[links.as_ptr() as u64, row, row, 1, row, 0]);
    args[12..18].copy_from_slice(&tokens);
    args[18] = through as u64;
    args[19] = floor;
    let mut result = [0; 7];
    // The mutable row is exclusively owned by this heap, and it was
    // initialized by the diagnostic allocator with its exact row geometry.
    let status = unsafe { mech_compact_closed_v2(heap, args.as_ptr(), result.as_mut_ptr()) };
    assert_eq!((status.code, status.origin), (0, 0));
    let view: View = result[..6].try_into().unwrap();
    assert_eq!(view[1..5], tokens[1..5]);
    assert!(result[6] <= view[1]);
    (view, result[6] as usize)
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

    let budget = ManagedMemoryBudget::new(1024 * 1024);
    let capacity = (PAGE / 3 + 1) as u64;
    let mut copied = 0;
    let mut replaced = 0;

    let mut prior = Prior::new();
    let mut compared = 0;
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
        let mut tokens = [0; 6];
        assert_eq!(unsafe { mech_compact_allocate(&mut heap, capacity, 8, 8, 1, tokens.as_mut_ptr()) }, 0);
        tokens[1] = capacity;
        tokens[4] = capacity;
        let mut returned = tokens;
        let mut used = 0;

        let mut a = 0;
        let mut b = 0;
        let mut select = || {
            let start = Instant::now();
            (returned, used) = selected_tokens(&mut heap, tokens, data, &oracle.links, through, floor);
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
        let expected = &prior.tokens[..size];
        let complete = expected.iter().take_while(|&&token|
            (token >> 25) as usize + (token & 511) as usize <= PAGE - LOOKAHEAD).count();
        // The exclusive heap still owns this initialized part of the output.
        let selected = unsafe { std::slice::from_raw_parts(returned[0] as *const u64, used) };
        if selected != &expected[..complete] {
            let index = selected.iter().zip(expected).position(|(a,b)| a != b);
            panic!("page {page}, floor {floor}, first mismatch {index:?}, {} actual {complete} expected",
                selected.len());
        }
        compared += complete;
        copied += heap.counters.initialized_bytes_copied;
        replaced += usize::from(returned[5] != tokens[5]);
        drop(heap);
        assert_eq!(budget.used_bytes(), 0);
    }
    eprintln!("worker copies {copied} bytes, changed backing {replaced} pages");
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
