// Link the same compact program as compact.py. Read a binary cube instead of
// asking rustc to parse millions of literals. Keep I/O outside the entry timer.
#![allow(dead_code, unused_imports)]
mod compact_runtime;
use compact_runtime::{Heap, NativeStatus, OwnerStorage};
use std::{ffi::c_void, hint::black_box, io::Read, time::Instant};

unsafe extern "C" {
    fn mech_compact_closed_v2(
        heap: *mut c_void,
        input: *const u64,
        output: *mut u64,
    ) -> NativeStatus;
}

fn main() {
    let args = std::env::args().collect::<Vec<_>>();
    let side = args[1].parse::<usize>().unwrap();
    let steps = args[2].parse::<u64>().unwrap();
    let samples = args[3].parse::<usize>().unwrap();
    assert!(side >= 2 && side.is_power_of_two() && steps > 0);
    let length = side.checked_pow(3).unwrap();
    // Stream one immutable input. Keep a second GiB free for class C.
    let mut cells = Vec::with_capacity(length);
    let mut reader = std::io::stdin().lock();
    let mut buf = vec![0; 1 << 18];
    while cells.len() < length {
        let k = ((length - cells.len()) * 8).min(buf.len());
        reader.read_exact(&mut buf[..k]).unwrap();
        cells.extend(
            buf[..k]
                .chunks_exact(8)
                .map(|b| u64::from_le_bytes(b.try_into().unwrap())),
        );
    }
    assert_eq!(reader.read(&mut buf).unwrap(), 0);
    for iteration in 1..=samples {
        let n = length as u64;
        let input = [cells.as_ptr() as u64, n, n, 1, n, 0, side as u64, steps];
        let mut output = u64::MAX;
        let mut storage = OwnerStorage::default();
        let mut heap = Heap::with_owner_storage(&mut storage);
        let start = Instant::now();
        // SAFETY: the driver checks this exact port order, ABI and element
        // type on both the original and decoded artifacts before linking.
        let status = unsafe {
            mech_compact_closed_v2(
                (&mut heap as *mut Heap).cast(),
                black_box(input.as_ptr()),
                &mut output,
            )
        };
        let elapsed = start.elapsed().as_secs_f64();
        assert_eq!(status.status, 0, "origin {}", status.origin);
        let value = f64::from_bits(output);
        assert!(value.is_finite());
        println!(
            "{} {} {} {}",
            iteration, elapsed, value, heap.counters.peak_payload_bytes
        );
        heap.discard_private();
        assert_eq!(heap.counters.live_payload_bytes, 0);
    }
}
