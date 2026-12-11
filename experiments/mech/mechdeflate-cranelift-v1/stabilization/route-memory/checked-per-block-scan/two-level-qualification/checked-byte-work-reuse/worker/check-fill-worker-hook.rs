
mod compiled;
mod serial;
mod windows;

use mech_core::ManagedMemoryBudget;
use std::{env, fs, thread};
use windows::{BACKING, CHUNK, EXTENT, Kernels, with_windows};
const ROW: usize = 98304;
type History = serial::History;

unsafe extern "C" {
    fn window_rebase(a: usize, b: usize, c: usize, d: usize, e: usize);
    fn window_scan(a: usize, b: usize, c: usize, d: usize, e: usize);
}

fn packet(data: &[u8], state: &mut History, start: usize) -> [usize; 18] {
    [
        start, start + CHUNK,
        state.heads.as_mut_ptr() as usize, ROW, 1, ROW,
        state.links.as_mut_ptr() as usize, ROW, 1, ROW,
        data.as_ptr() as usize, data.len(), 1, data.len(),
        ROW, ROW, 0, 0,
    ]
}

fn check(data: &[u8]) -> (usize, usize, usize) {
    // SAFETY: these are the vetted callbacks from the worker replay.
    let kernels = unsafe { Kernels::new(compiled::refill, window_rebase, window_scan) };
    let budget = ManagedMemoryBudget::new(BACKING);
    let mut expected = History::new();
    let mut state = History::new();
    for pos in [0, CHUNK] {
        expected.fill(data, pos);
        state.fill(data, pos);
    }
    let end = (data.len() - EXTENT) / CHUNK;
    let (installed, serial, refused) = with_windows(data, &budget, kernels, |cursor| {
        let mut installed = 0;
        let mut serial = 0;
        let mut refused = 0;
        for index in 2..end {
            let start = index * CHUNK;
            state.rebase(start);
            let args = packet(data, &mut state, start);
            if index == 2 {
                for (lane, bad) in [
                    (1, args[1] - 1),
                    (3, ROW - 1),
                    (6, args[2]),
                    (10, args[10] + 1),
                    (11, args[11] - 1),
                    (14, ROW - 1),
                ] {
                    let mut wrong = args;
                    wrong[lane] = bad;
                    // The rejected lanes are validated before dereference.
                    assert!(!unsafe { windows::fill_worker_hook::install(cursor, data, &wrong) });
                    refused += 1;
                }
            }
            // Deliberately skip the producer once per stripe. The serial leaf
            // receives the exact same admitted row views and immutable loan.
            if index % 8 == 7 {
                unsafe { compiled::refill( args[10], args[2], args[6], start, CHUNK) };
                serial += 1;
            } else {
                while !unsafe { windows::fill_worker_hook::install(cursor, data, &args) } {
                    thread::yield_now();
                }
                installed += 1;
            }
            expected.fill(data, start);
            assert_eq!(&state.heads, &expected.heads, "heads at {start}");
            assert_eq!(&state.links, &expected.links, "links at {start}");
        }
        (installed, serial, refused)
    }).expect("bounded prepared windows");
    assert_eq!(budget.used_bytes(), 0);
    assert_eq!(installed + serial, end - 2);
    (installed, serial, refused)
}

fn main() {
    for path in env::args().skip(1) {
        let data = fs::read(&path).unwrap();
        let (installed, serial, refused) = check(&data);
        println!("{} {installed} {serial} {refused}", path.rsplit('/').next().unwrap());
    }
}
