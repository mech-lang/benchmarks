mod oracle;
mod windows;
use mech_core::ManagedMemoryBudget;
use std::{
    env, fs,
    sync::atomic::{AtomicUsize, Ordering},
    thread,
};
use windows::{BACKING, CHUNK, EXTENT, Kernels, with_windows};
unsafe extern "C" {
    fn window_refill(a: usize, b: usize, c: usize, d: usize, e: usize);
    fn window_rebase(a: usize, b: usize, c: usize, d: usize, e: usize);
    fn window_scan(a: usize, b: usize, c: usize, d: usize, e: usize);
}

fn kernels() -> Kernels {
    // SAFETY: linked only against the three pinned, independently emitted
    // Cranelift callbacks with five word arguments and no return values.
    unsafe { Kernels::new(window_refill, window_rebase, window_scan) }
}
fn check(data: &[u8]) -> usize {
    let budget = ManagedMemoryBudget::new(BACKING);
    let count = with_windows(data, &budget, kernels(), |cursor| {
        assert_eq!(budget.used_bytes(), BACKING);
        assert!(
            cursor
                .with_page(&data[..data.len() - 1], 2, |_| ())
                .is_none()
        );
        assert!(cursor.with_page(data, 1, |_| ()).is_none());
        assert!(
            cursor
                .with_page(data, (data.len() - EXTENT) / CHUNK, |_| ())
                .is_none()
        );
        let mut n = 0;
        oracle::check(data, |page, expected| {
            loop {
                let actual = cursor.with_page(data, page, |words| {
                    if words != expected {
                        let at = words
                            .iter()
                            .zip(expected)
                            .position(|(a, b)| a != b)
                            .unwrap();
                        panic!(
                            "page {page} word {at} differs: {:x} versus {:x}",
                            words[at], expected[at]
                        );
                    }
                });
                if actual.is_some() {
                    break;
                }
                thread::yield_now();
            }
            assert!(cursor.with_page(data, page - 1, |_| ()).is_none());
            n += 1;
        });
        n
    })
    .unwrap();
    assert_eq!(budget.used_bytes(), 0);
    assert_eq!(count, (data.len() - EXTENT) / CHUNK - 2);
    count
}

static VISITS: AtomicUsize = AtomicUsize::new(0);
fn boundaries() {
    let input = vec![37u8; (1 << 20) + 1];
    let budget = ManagedMemoryBudget::new(BACKING);
    assert!(
        with_windows(&input[..1 << 20], &budget, kernels(), |_| panic!(
            "short input"
        ))
        .is_none()
    );
    let claim = budget.reserve_capacity(1).unwrap();
    assert!(
        with_windows(&input, &budget, kernels(), |_| panic!(
            "insufficient backing"
        ))
        .is_none()
    );
    assert_eq!(budget.used_bytes(), 1);
    drop(claim);
    assert_eq!(
        with_windows(&input, &budget, kernels(), |_| {
            VISITS.fetch_add(1, Ordering::Relaxed);
            Err::<(), _>(7)
        }),
        Some(Err(7))
    );
    assert_eq!(budget.used_bytes(), 0);
    assert_eq!(VISITS.load(Ordering::Relaxed), 1);
    let first = check(&input);
    let second = vec![0u8; 2 * 1024 * 1024 + EXTENT];
    let (left, right) = thread::scope(|scope| {
        let a = scope.spawn(|| check(&input));
        let b = scope.spawn(|| check(&second));
        (a.join().unwrap(), b.join().unwrap())
    });
    assert_eq!(first, left);
    println!(
        "boundaries {BACKING} {} {first} {right}",
        windows::PAGE_WORDS
    );
}
fn main() {
    boundaries();
    for name in env::args().skip(1) {
        let data = fs::read(&name).unwrap();
        let count = check(&data);
        println!(
            "{} {} {count}",
            std::path::Path::new(&name)
                .file_name()
                .unwrap()
                .to_str()
                .unwrap(),
            data.len()
        );
    }
}
