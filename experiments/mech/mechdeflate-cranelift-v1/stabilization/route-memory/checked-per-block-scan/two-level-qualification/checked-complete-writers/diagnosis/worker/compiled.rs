//! Exercise a whole checked phase through its ordinary compact numeric ABI.
#[repr(C)]
struct ResultPair {
    status: u64,
    origin: u64,
}
unsafe extern "C" {
    fn mech_window_phase(heap: usize, input: *const u64, out: *mut u64) -> ResultPair;
}

/// # Safety
/// The worker must own two disjoint initialized 98,304-element u16 rows
/// and borrow at least at + count + 4 bytes of immutable input.
pub unsafe extern "C" fn refill(raw: usize, heads: usize, links: usize, at: usize, count: usize) {
    assert_eq!(count, 16384);
    assert_eq!(at % 16384, 0);
    let end = at + count;
    let len = end + 4;
    let row = 98304;
    let args: [usize; 18] = [
        at, end, heads, row, 1, row, links, row, 1, row, raw, len, 1, len, 1, 1, 0, 0,
    ];
    let mut out = 0u64;
    // SAFETY: the emitted leaf has no calls, heap accesses or escaping
    // references. Its only out parameter is the single handoff word.
    let r = unsafe { mech_window_phase(0, args.as_ptr().cast(), &mut out) };
    assert_eq!((r.status, r.origin), (0, 0));
}
