#[path = "../prepared-match-subrange.rs"]
mod prepared_match_packets;
mod windows;

use mech_core::ManagedMemoryBudget;
use mech_gpu::native_artifact::compact_runtime::{Heap, NativeStatus, OwnerStorage};
use std::{
    alloc::{GlobalAlloc, Layout},
    ffi::c_void,
    fs,
    io::{self, BufRead, BufWriter, Write},
    ptr,
    time::Instant,
};

unsafe extern "C" {
    fn mi_malloc_aligned(size: usize, alignment: usize) -> *mut u8;
    fn mi_zalloc_aligned(size: usize, alignment: usize) -> *mut u8;
    fn mi_realloc_aligned(data: *mut u8, size: usize, alignment: usize) -> *mut u8;
    fn mi_malloc(size: usize) -> *mut c_void;
    fn mi_free(data: *mut c_void);
    fn mech_compact_closed_v2(heap: *mut Heap<'_>, input: *const u64, output: *mut u64) -> NativeStatus;
    fn libdeflate_set_memory_allocator(
        alloc: unsafe extern "C" fn(usize) -> *mut c_void,
        free: unsafe extern "C" fn(*mut c_void),
    );
    fn libdeflate_alloc_compressor(level: i32) -> *mut c_void;
    fn libdeflate_free_compressor(c: *mut c_void);
    fn libdeflate_deflate_compress_bound(c: *const c_void, input: usize) -> usize;
    fn libdeflate_deflate_compress(
        c: *mut c_void, input: *const u8, len: usize, output: *mut u8, capacity: usize,
    ) -> usize;
}

struct Alloc;
unsafe impl GlobalAlloc for Alloc {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        unsafe { mi_malloc_aligned(layout.size(), layout.align()) }
    }
    unsafe fn alloc_zeroed(&self, layout: Layout) -> *mut u8 {
        unsafe { mi_zalloc_aligned(layout.size(), layout.align()) }
    }
    unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, len: usize) -> *mut u8 {
        unsafe { mi_realloc_aligned(ptr, len, layout.align()) }
    }
    unsafe fn dealloc(&self, ptr: *mut u8, _: Layout) {
        unsafe { mi_free(ptr.cast()) };
    }
}
#[global_allocator]
static ALLOCATOR: Alloc = Alloc;

fn encode(data: &[u8], grouped: bool) -> (u128, Vec<u8>, windows::Stats) {
    let start = Instant::now();
    let memory = ManagedMemoryBudget::new(384 * 1024 * 1024);
    let mut storage = OwnerStorage::default();
    let mut heap = Heap::try_with_owner_storage_and_budget(&mut storage, &memory).unwrap();
    let n = data.len() as u64;
    let mut out = [0; 6];
    let prefix = [0u8;1];
    let args = [data.as_ptr() as u64,n,n,1,n,0,prefix.as_ptr() as u64,0,0,1,0,0];
    let mut run = || unsafe { mech_compact_closed_v2(&mut heap, args.as_ptr(), out.as_mut_ptr()) };
    let (status, groups) = if grouped {
        windows::within(data, &memory, run)
    } else {
        (run(),windows::Stats::default())
    };
    assert_eq!((status.status,status.origin), (0,0));
    let stream = unsafe { heap.take_u8_owned(out) }.unwrap();
    drop(heap);
    let elapsed = start.elapsed().as_nanos();
    let stream = stream.as_slice().to_vec();
    (elapsed, stream, groups)
}

fn peer(data: &[u8]) -> (u128, Vec<u8>, windows::Stats) {
    let capacity = unsafe { libdeflate_deflate_compress_bound(ptr::null(),data.len()) };
    let start = Instant::now();
    let c = unsafe { libdeflate_alloc_compressor(6) };
    assert!(!c.is_null());
    let mut bytes = Vec::<u8>::with_capacity(capacity);
    let len = unsafe {
        libdeflate_deflate_compress(c,data.as_ptr(),data.len(),bytes.as_mut_ptr(),capacity)
    };
    unsafe { libdeflate_free_compressor(c) };
    assert!(len != 0 && len <= capacity);
    unsafe { bytes.set_len(len) };
    (start.elapsed().as_nanos(),bytes,windows::Stats::default())
}

fn main() {
    unsafe { libdeflate_set_memory_allocator(mi_malloc, mi_free) };
    let mut output = BufWriter::new(io::stdout().lock());
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let (order, name) = line.split_once(' ').unwrap();
        let data = fs::read(name).unwrap();
        let order = order.as_bytes();
        assert_eq!(order.len(), 3);
        let mut results: [Option<_>;3] = [None,None,None];
        for actor in order {
            let (index, result) = match actor {
                b's' => (0,encode(&data,false)),
                b'g' => (1,encode(&data,true)),
                b'c' => (2,peer(&data)),
                _ => panic!("expected the two Mech routes and pinned peer"),
            };
            assert!(results[index].replace(result).is_none());
        }
        let [serial,grouped,libdeflate] = results.map(Option::unwrap);
        assert_eq!(serial.1, grouped.1);
        assert_eq!(grouped.1, libdeflate.1);
        writeln!(output,"{} {} {} {} {} {} {}",serial.0,grouped.0,libdeflate.0,grouped.1.len(),
                 grouped.2.calls,grouped.2.hits,grouped.2.tokens).unwrap();
        output.write_all(&grouped.1).unwrap();
        output.flush().unwrap();
    }
}
