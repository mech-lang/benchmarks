use std::{thread, time::Instant};

const WINDOW: usize = 32_768;
const BUCKETS: usize = 65_536;
const SEED: u16 = WINDOW as u16;
const WORKERS: usize = 4;
const WORKER_STACK_BYTES: usize = 64 * 1024;

unsafe extern "C" {
    fn mech_diagnostic_index_epoch(
        input: *const u8, heads: *mut u16, links: *mut u16,
        start: u64, stop: u64, bias: u64,
    );
    fn mech_diagnostic_seed_epoch(
        input: *const u8, heads: *mut u16, links: *mut u16,
        start: u64, stop: u64, bias: u64,
    );
}

fn fill_stripe(input: &[u8], links: &mut [u16], heads: &mut [u16], begin: usize) {
    heads.fill(0);
    if begin == 0 {
        heads[0] = SEED;
        links[0] = SEED;
    } else {
        let left = begin - WINDOW;
        let preceding_epoch = &input[left..begin + 3];
        let start = u64::from(left == 0);
        // The seed loop only loads the input and sets the hash head.
        // Slice length covers the last 4-byte key. No output is accessed.
        unsafe {
            mech_diagnostic_seed_epoch(
                preceding_epoch.as_ptr(), heads.as_mut_ptr(), std::ptr::null_mut(),
                start, WINDOW as u64, 0,
            );
        }
    }
    let mut base = begin;
    for output in links.chunks_mut(WINDOW) {
        if base != begin {
            for head in &mut *heads {
                *head = head.saturating_sub(SEED);
            }
        }
        let source = &input[base..base + output.len() + 3];
        let start = u64::from(base == 0);
        // All loads and stores are within this epoch's slices. The callback
        // starts at one for the first epoch, whose first link has its seed.
        unsafe {
            mech_diagnostic_index_epoch(
                source.as_ptr(), heads.as_mut_ptr(), output.as_mut_ptr(),
                start, output.len() as u64, u64::from(SEED),
            );
        }
        base += output.len();
    }
}

fn build(input: &[u8], links: &mut [u16], heads: &mut [u16], workers: usize)
    -> std::io::Result<()>
{
    assert_eq!(links.len() + 3, input.len());
    assert!(!links.is_empty());
    let epochs = links.len().div_ceil(WINDOW);
    assert!((1..=WORKERS.min(epochs)).contains(&workers));
    assert_eq!(heads.len(), BUCKETS * workers);

    let stop = links.len();
    thread::scope(|scope| {
        let mut rest = links;
        let mut begin = 0;
        for (worker, local_heads) in heads.chunks_exact_mut(BUCKETS).enumerate() {
            let end = stop.min(WINDOW * (epochs * (worker + 1) / workers));
            let (output, remaining) = rest.split_at_mut(end - begin);
            rest = remaining;
            if worker + 1 == workers {
                fill_stripe(input, output, local_heads, begin);
            } else {
                thread::Builder::new()
                    .stack_size(WORKER_STACK_BYTES)
                    .spawn_scoped(scope, move || fill_stripe(input, output, local_heads, begin))?;
            }
            begin = end;
        }
        Ok(())
    })
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args_os();
    let _ = args.next();
    let input = std::fs::read(args.next().expect("input fixture"))?;
    let expected = std::fs::read(args.next().expect("indexed links oracle"))?;
    let stop = input.len() - 3;
    assert_eq!(expected.len(), stop * 2);
    let mut links = vec![0u16; stop];
    let mut scratch = vec![0u16; BUCKETS * WORKERS];
    for workers in [1, 2, 4] {
        links.fill(0x125);
        let start = Instant::now();
        build(&input, &mut links, &mut scratch[..BUCKETS * workers], workers)?;
        let ns = start.elapsed().as_nanos();
        for (i, (pair, actual)) in expected.chunks_exact(2).zip(&links).enumerate() {
            assert_eq!(u16::from_le_bytes([pair[0], pair[1]]), *actual, "link {i}");
        }
        println!("{{\"workers\":{workers},\"links\":{stop},\"elapsed_ns\":{ns},\"equal\":true}}");
    }
    Ok(())
}
