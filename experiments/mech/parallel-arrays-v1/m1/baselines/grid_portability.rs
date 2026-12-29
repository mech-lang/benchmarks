// Link the same compact program as compact.py. Read a binary cube instead of
// asking rustc to parse millions of literals. Keep I/O outside the entry timer.
#![allow(dead_code, unused_imports)]
mod compact_runtime;
use compact_runtime::{Heap, NativeStatus, OwnerStorage};
use std::{ffi::c_void, hint::black_box, io::Read, time::Instant};

unsafe extern "C" {
    #[cfg(grid_metal_storage)]
    fn mech_metal_grid_allocate(bytes: usize) -> *mut u8;
    #[cfg(grid_metal_storage)]
    fn mech_metal_grid_release(p: *mut u8);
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
    #[cfg(not(grid_metal_storage))]
    let mut cells = Vec::with_capacity(length);
    // Both GPU implementations read directly into a shared input buffer
    // before the timer. The worker retains this binding across all levels.
    #[cfg(grid_metal_storage)]
    let cells = {
        assert!(cfg!(target_endian = "little"));
        let bytes = length.checked_mul(8).unwrap();
        let p = unsafe { mech_metal_grid_allocate(bytes) };
        assert!(!p.is_null());
        // SAFETY: Metal returns a fresh, host-accessible span of this
        // exact length. Initialize all bytes before borrowing a slice.
        unsafe {
            p.write_bytes(0, bytes);
            std::slice::from_raw_parts_mut(p, bytes)
        }
    };
    let mut reader = std::io::stdin().lock();
    let mut buf = vec![0; 1 << 18];
    #[cfg(grid_metal_storage)]
    reader.read_exact(cells).unwrap();
    #[cfg(not(grid_metal_storage))]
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
    // Compile every grid pipeline on a tiny separate problem. Never
    // use any value, allocation or measured output from it in a trial.
    #[cfg(grid_metal_storage)]
    if args.get(4).is_some_and(|arg| arg == "prepare") {
        let tiny = [0u64; 512];
        let input = [tiny.as_ptr() as u64, 512, 512, 1, 512, 0, 8, 2];
        let mut output = u64::MAX;
        let mut storage = OwnerStorage::default();
        let mut heap = Heap::with_owner_storage(&mut storage);
        // SAFETY: same validated input and result layout as the measured call.
        let status = unsafe {
            mech_compact_closed_v2((&mut heap as *mut Heap).cast(), input.as_ptr(), &mut output)
        };
        assert_eq!((status.status, output), (0, 0));
        heap.discard_private();
        eprintln!("metal-ready");
    }
    for iteration in 1..=samples {
        let n = length as u64;
        let input = [cells.as_ptr() as u64, n, n, 1, n, 0, side as u64, steps];
        let mut output = u64::MAX;
        let mut storage = OwnerStorage::default();
        let mut heap = Heap::with_owner_storage(&mut storage);
        #[cfg(grid_metal_storage)]
        unsafe {
            // The linked Metal bridge owns each backing until this heap
            // releases its final view and discards its scratch storage.
            heap.share_grid_pages(mech_metal_grid_allocate, mech_metal_grid_release);
        }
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
        if heap.parallel_batches != 0 {
            eprintln!(
                "grid-team {} {}",
                heap.parallel_peak_workers, heap.parallel_batches
            );
        }
        heap.discard_private();
        assert_eq!(heap.counters.live_payload_bytes, 0);
    }
    #[cfg(grid_metal_storage)]
    unsafe {
        // No heap or command still borrows the input.
        mech_metal_grid_release(cells.as_mut_ptr());
    }
}
