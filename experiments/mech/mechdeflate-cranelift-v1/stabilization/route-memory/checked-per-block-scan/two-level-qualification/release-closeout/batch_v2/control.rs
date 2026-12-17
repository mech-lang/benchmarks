use mech_gpu::native_artifact::compact_runtime::{Heap, NativeStatus, OwnerStorage, View};
mod pinned_allocator;
#[global_allocator]
static ALLOCATOR: pinned_allocator::PinnedMimalloc = pinned_allocator::PinnedMimalloc;

unsafe extern "C" {
    fn mech_compact_closed_v2(
        context: *mut std::ffi::c_void,
        input: *const u64,
        output: *mut u64,
    ) -> NativeStatus;
}

#[repr(C)]
pub struct ResultBuffer {
    data: *mut u8,
    len: usize,
    cap: usize,
}

// SAFETY: the driver builds the two six-word arguments from the pinned port layout.
// The input and prefix stay live throughout the call and the output is transferred once.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn run_f(args: *const u64, view: *mut View, out: *mut ResultBuffer) -> i32 {
    // SAFETY: the caller prepares one exclusive six-word output lane.
    let view = unsafe { &mut *view };
    let mut storage = OwnerStorage::default();
    let mut heap = Heap::with_owner_storage(&mut storage);
    let status =
        unsafe { mech_compact_closed_v2((&mut heap as *mut Heap).cast(), args, view.as_mut_ptr()) };
    if status.status != 0 {
        return 1;
    }
    let Ok(data) = (unsafe { heap.take_u8(*view) }) else {
        return 2;
    };
    if heap.counters.live_payload_bytes != 0 {
        return 3;
    }
    let (data, len, cap) = data.into_raw_parts();
    // SAFETY: caller provides one writable return slot per invocation.
    unsafe { out.write(ResultBuffer { data, len, cap }) };
    0
}

#[unsafe(no_mangle)]
pub unsafe extern "C" fn release_f(out: ResultBuffer) {
    // SAFETY: called exactly once per owned vector returned by run_f.
    unsafe { drop(Vec::from_raw_parts(out.data, out.len, out.cap)) }
}
