mod serial;
mod windows;

use mech_core::ManagedMemoryBudget;
use std::{env, fs, thread};
use windows::{BACKING, CHUNK, EXTENT, Kernels, read::State, with_windows};
unsafe extern "C" {
    fn window_refill(a: usize, b: usize, c: usize, d: usize, e: usize);
    fn window_rebase(a: usize, b: usize, c: usize, d: usize, e: usize);
    fn window_scan(a: usize, b: usize, c: usize, d: usize, e: usize);
}
fn kernels() -> Kernels {
    unsafe { Kernels::new(window_refill, window_rebase, window_scan) }
}

fn check(data: &[u8]) -> [u64; 8] {
    let budget = ManagedMemoryBudget::new(BACKING);
    let mut stats = [0u64; 8];
    let mut history = serial::History::new();
    let mut replay = serial::History::new();
    for base in [0, CHUNK] {
        history.fill(data, base);
        replay.fill(data, base);
    }
    let mut output = vec![0u64; 50000];
    let mut expected = vec![0u64; 50000];
    let mut counts = [9u32; 320];
    let mut reference = [9u32; 320];
    let end = (data.len() - EXTENT) / CHUNK;
    with_windows(data, &budget, kernels(), |consumer| {
        for index in 2..end {
            let start = index * CHUNK;
            let through = start + CHUNK;
            history.fill(data, start);
            let skip = index % 13 == 7;
            if skip {
                // Skip one complete page and execute the serial path.
                replay.fill(data, start);
                assert!(replay.heads == history.heads && replay.links == history.links);
                stats[7] += 1;
                continue;
            }
            replay.rebase(start);
            loop {
                let ready = consumer.prepared(data, start, |page| {
                    assert!(!page.install(
                        start,
                        through - 1,
                        &mut replay.heads,
                        &mut replay.links
                    ));
                    assert!(!page.install(
                        start + 1,
                        through,
                        &mut replay.heads,
                        &mut replay.links
                    ));
                    assert!(page.install(start, through, &mut replay.heads, &mut replay.links));
                    if replay.heads != history.heads || replay.links != history.links {
                        let delta = |a: &[u16], b: &[u16]| {
                            a.iter()
                                .zip(b)
                                .position(|(a, b)| a != b)
                                .map(|i| (i, a[i], b[i]))
                        };
                        panic!(
                            "wrong history at {index} heads {:?} links {:?}",
                            delta(&replay.heads, &history.heads),
                            delta(&replay.links, &history.links)
                        );
                    }
                    stats[0] += 1;
                    let floor = page.test_floor();
                    let mut pos = start;
                    let mut covered = start;
                    while pos < through {
                        let lazy = page.has_lazy(pos);
                        let lazy_floor = page.minimum_lazy(pos).max(4);
                        for (test, attempts) in [(floor, 35), (lazy_floor, 17)] {
                            if attempts == 17 && !lazy {
                                continue;
                            }
                            let Some(hit) = page.query(pos, test, attempts, through) else {
                                continue;
                            };
                            let answer = history.query(data, pos, test, attempts);
                            assert_eq!(
                                (hit.width, hit.distance),
                                answer,
                                "query {pos} {test} {attempts}"
                            );
                            stats[if attempts == 17 { 2 } else { 1 }] += 1;
                            if attempts == 35 && hit.literals > 1 {
                                assert_eq!(answer.1, 0);
                                if pos >= covered {
                                    covered = pos + hit.literals;
                                    for k in pos + 1..covered {
                                        assert_eq!(
                                            history.query(data, k, test, attempts),
                                            (test, 0)
                                        );
                                    }
                                    stats[3] += hit.literals as u64;
                                }
                            }
                            if pos % 29 == 0 {
                                for f in [3, 4, 6, 8, 17, 32, 64] {
                                    if let Some(alt) = page.query(pos, f, attempts, through) {
                                        assert_eq!(
                                            (alt.width, alt.distance),
                                            history.query(data, pos, f, attempts),
                                            "alternate {pos} {f} {attempts}"
                                        );
                                    }
                                }
                                assert!(page.query(pos, 65, attempts, through).is_none());
                                assert!(page.query(pos, test, attempts, through - 1).is_none());
                                assert!(page.query(pos, test, 16, through).is_none());
                            }
                        }
                        if !page.has_packet(pos) {
                            pos += 1;
                            continue;
                        }
                        let begin = if index % 2 == 0 {
                            start - WINDOW_BACK
                        } else {
                            pos
                        };
                        let state = State {
                            position: pos,
                            tokens: 2,
                            seen: 13,
                        };
                        let before = counts;
                        let unused = [0x8765u64; 10];
                        output[0..10].copy_from_slice(&unused);
                        let mut denied =
                            |s: State,
                             b: usize,
                             limit: usize,
                             indexed: usize,
                             minimum: usize,
                             capacity: usize| {
                                assert!(
                                    page.commit(
                                        s,
                                        b,
                                        limit,
                                        indexed,
                                        minimum,
                                        &mut output[..capacity],
                                        &mut counts
                                    )
                                    .is_none()
                                );
                                assert_eq!(counts, before);
                                assert_eq!(&output[0..10], &unused);
                            };
                        let absolute_end = page.packet_end(pos);
                        denied(state, begin, absolute_end, through, floor, 50000);
                        denied(state, begin, through - 1, through - 1, floor, 50000);
                        denied(state, begin, through - 1, through, floor + 1, 50000);
                        denied(state, pos + 1, through - 1, through, floor, 50000);
                        denied(state, begin, through - 1, through, floor, 5);
                        denied(
                            State {
                                tokens: 49996,
                                ..state
                            },
                            begin,
                            through - 1,
                            through,
                            floor,
                            50000,
                        );
                        denied(
                            State {
                                seen: usize::MAX,
                                ..state
                            },
                            begin,
                            through - 1,
                            through,
                            floor,
                            50000,
                        );
                        let result = page
                            .commit(
                                state,
                                begin,
                                through - 1,
                                through,
                                floor,
                                &mut output,
                                &mut counts,
                            )
                            .unwrap();
                        let (at, n, seen) = history.scan(
                            data,
                            pos,
                            absolute_end,
                            through,
                            begin,
                            floor,
                            &mut expected,
                            &mut reference,
                        );
                        assert_eq!(
                            result,
                            State {
                                position: at,
                                tokens: n + 2,
                                seen: 13 + seen
                            },
                            "group from {pos} floor {floor}"
                        );
                        assert_eq!(
                            &output[2..result.tokens],
                            &expected[..n],
                            "token group {pos}"
                        );
                        if counts != reference {
                            let i = (0..320).find(|&i| counts[i] != reference[i]).unwrap();
                            panic!("group {pos} symbol {i} {} != {}", counts[i], reference[i])
                        }
                        stats[4] += 1;
                        stats[5] += n as u64;
                        stats[6] += (result.position - pos) as u64;
                        pos += 1;
                    }
                });
                if ready.is_some() {
                    break;
                }
                thread::yield_now();
            }
        }
    })
    .unwrap();
    assert_eq!(budget.used_bytes(), 0);
    assert_eq!(stats[0] + stats[7], end as u64 - 2);
    stats
}
const WINDOW_BACK: usize = 11631;
fn main() {
    for name in env::args().skip(1) {
        let data = fs::read(&name).unwrap();
        let stats = check(&data);
        println!(
            "{} {:?}",
            std::path::Path::new(&name)
                .file_name()
                .unwrap()
                .to_str()
                .unwrap(),
            stats
        );
    }
}
