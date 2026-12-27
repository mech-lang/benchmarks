// Compact ABI transport only. Bounds, partitioning, traversal, and all
// concatenation of the output vertices run inside the single Mech entry.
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
    let n = args[1].parse::<u64>().unwrap();
    let samples = args[2].parse::<usize>().unwrap();
    assert!((1..=100_000_000).contains(&n));
    let mut cells = Vec::with_capacity(2 * n as usize);
    let mut reader = std::io::stdin().lock();
    let mut buf = vec![0; 1 << 18];
    while cells.len() < 2 * n as usize {
        let k = ((2 * n as usize - cells.len()) * 4).min(buf.len());
        reader.read_exact(&mut buf[..k]).unwrap();
        cells.extend(
            buf[..k]
                .chunks_exact(4)
                .map(|b| f64::from(u32::from_le_bytes(b.try_into().unwrap()))),
        );
    }
    assert_eq!(reader.read(&mut buf).unwrap(), 0);
    let input = [cells.as_ptr() as u64, 2 * n, 2 * n, n, 2, 0, n];
    for iteration in 0..=samples {
        let mut output = [0u64; 6];
        let mut storage = OwnerStorage::default();
        let mut heap = Heap::with_owner_storage(&mut storage);
        let start = Instant::now();
        // SAFETY: the driver verifies closed-v2 signature, types and port
        // order before linking. The immutable points live across all calls.
        let status = unsafe {
            mech_compact_closed_v2(
                (&mut heap as *mut Heap).cast(),
                black_box(input.as_ptr()),
                output.as_mut_ptr(),
            )
        };
        let elapsed = start.elapsed().as_secs_f64();
        assert_eq!(status.status, 0, "origin {}", status.origin);
        let [ptr, len, capacity, rows, cols, _] = output;
        assert_eq!((rows, cols), (1, len));
        assert!(ptr != 0 && len > 0 && len <= n && len <= capacity);
        // SAFETY: the compiler returns a live U64 row backed by this heap
        // until discard_private, with the length and shape checked above.
        let ids = unsafe { std::slice::from_raw_parts(ptr as *const u64, len as usize) };
        let mut bytes = Vec::with_capacity(len as usize * 4);
        for &id in ids {
            assert!((1..=n).contains(&id));
            bytes.extend_from_slice(&((id - 1) as u32).to_le_bytes());
        }
        std::fs::write(format!("mech-{iteration}.bin"), bytes).unwrap();
        println!(
            "{} {} {} {}",
            iteration, elapsed, len, heap.counters.peak_payload_bytes
        );
        heap.discard_private();
        assert_eq!(heap.counters.live_payload_bytes, 0);
    }
}
