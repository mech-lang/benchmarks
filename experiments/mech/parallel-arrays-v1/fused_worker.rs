//! Schedule two Mech-generated objects. No force or integration arithmetic
//! lives here. All packing, dispatch and per-step scheduling are timed.
use std::{
    hint::black_box,
    io::{self, Read, Write},
    time::Instant,
};

const TILE: usize = 8;
type Sources = [f64; 4 * TILE];
type Rows = [f64; 3 * TILE];

unsafe extern "C" {
    fn mech_stream(frame: *mut f64, turns: usize, data: *const f64, words: usize) -> i32;
    fn mech_observe(frame: *const f64, output: *mut f64);
}

// The generic fused object declares this symbol even when there are no
// remaining power operations.
#[unsafe(no_mangle)]
pub extern "C" fn mech_fused_pow(x: f64, y: f64) -> f64 {
    x.powf(y)
}

#[cfg(destination)]
fn forces(p: &[Sources], start: usize, chunk: &mut [Rows], words: &[f64]) {
    let mut frame = [0.0; 52];
    for (targets, result) in p[start..].iter().zip(chunk) {
        frame[..3 * TILE].fill(0.0);
        for j in 0..3 {
            let offset = 25 + j * (TILE + 1);
            frame[offset..offset + TILE].copy_from_slice(&targets[j * TILE..(j + 1) * TILE]);
        }
        // SAFETY: the selected source ABI is four words per body. All
        // destination inputs and accumulators are private to this call.
        let status = unsafe {
            mech_stream(
                frame.as_mut_ptr(),
                p.len() * TILE,
                words.as_ptr(),
                words.len(),
            )
        };
        assert_eq!(status, 0);
        result.copy_from_slice(&frame[..3 * TILE]);
    }
}

#[cfg(not(any(destination, symmetric)))]
fn forces(p: &[Sources], start: usize, chunk: &mut [Rows], words: &[f64]) {
    let mut frame = [0.0; 4 * TILE + 6];
    for (source, output) in p[start..].iter().zip(chunk) {
        for i in 0..TILE {
            frame[..3].fill(0.0);
            for j in 0..3 {
                frame[3 + 3 * TILE + j] = source[j * TILE + i];
            }
            // SAFETY: fused.py checks the frame, stream order, and ABI.
            // Each worker owns its frame, sharing only immutable source tiles.
            let status =
                unsafe { mech_stream(frame.as_mut_ptr(), p.len(), words.as_ptr(), words.len()) };
            assert_eq!(status, 0);
            for j in 0..3 {
                output[j * TILE + i] = frame[j];
            }
        }
    }
}

// Visit each off-diagonal pair of groups once, in increasing source
// order for both endpoints. On the diagonal keep only the first result.
#[cfg(symmetric)]
fn forces(p: &[Sources], start: usize, chunk: &mut [Rows], _words: &[f64]) {
    assert_eq!(start, 0);
    assert_eq!(p.len(), chunk.len());
    chunk.fill([0.0; 24]);
    let mut frame = [0.0; 56];
    let mut words = [0.0; 32];
    for i in 0..p.len() * 2 {
        for j in i..p.len() * 2 {
            for k in 0..4 {
                let x = 8 * k + (i % 2) * 4;
                let y = 8 * k + (j % 2) * 4;
                words[8 * k..8 * k + 4].copy_from_slice(&p[j / 2][y..y + 4]);
                words[8 * k + 4..8 * k + 8].copy_from_slice(&p[i / 2][x..x + 4]);
                if k < 3 {
                    frame[4 * k..4 * k + 4].copy_from_slice(&chunk[i / 2][x..x + 4]);
                    frame[12 + 4 * k..16 + 4 * k].copy_from_slice(&chunk[j / 2][y..y + 4]);
                }
            }
            // SAFETY: the ABI check verifies six four-lane state vectors and
            // eight four-lane streamed inputs. Both allocations live through the call.
            let status = unsafe { mech_stream(frame.as_mut_ptr(), 1, words.as_ptr(), words.len()) };
            assert_eq!(status, 0);
            for k in 0..3 {
                let x = 8 * k + (i % 2) * 4;
                let y = 8 * k + (j % 2) * 4;
                chunk[i / 2][x..x + 4].copy_from_slice(&frame[4 * k..4 * k + 4]);
                if i != j {
                    chunk[j / 2][y..y + 4].copy_from_slice(&frame[12 + 4 * k..16 + 4 * k]);
                }
            }
        }
    }
}

fn simulate(initial: &[f64], steps: usize, delta: f64, workers: usize) -> Vec<f64> {
    let n = initial.len() / 4;
    assert!(n > 0 && n % TILE == 0 && workers > 0);
    let mut p = vec![[0.0; 4 * TILE]; n / TILE];
    let mut velocity = vec![[0.0; 3 * TILE]; n / TILE];
    let mut acceleration = velocity.clone();
    for i in 0..n {
        for j in 0..3 {
            p[i / TILE][j * TILE + i % TILE] = initial[3 * i + j];
        }
        p[i / TILE][3 * TILE + i % TILE] = initial[3 * n + i];
    }
    #[cfg(destination)]
    let mut interleaved = vec![[0.0; 4]; n];
    for _ in 0..steps {
        #[cfg(destination)]
        let words = {
            for (block, tile) in interleaved.chunks_exact_mut(TILE).zip(&p) {
                for (i, body) in block.iter_mut().enumerate() {
                    for j in 0..4 {
                        body[j] = tile[j * TILE + i];
                    }
                }
            }
            interleaved.as_flattened()
        };
        #[cfg(not(destination))]
        let words = p.as_flattened();
        if workers == 1 {
            forces(&p, 0, &mut acceleration, words);
        } else {
            std::thread::scope(|scope| {
                let width = p.len().div_ceil(workers);
                let positions = &p;
                for (k, chunk) in acceleration.chunks_mut(width).enumerate() {
                    scope.spawn(move || forces(positions, k * width, chunk, words));
                }
            });
        }
        for ((pos, vel), acc) in p.iter_mut().zip(&mut velocity).zip(&acceleration) {
            let mut input = [0.0; 9 * TILE + 1];
            input[..3 * TILE].copy_from_slice(&pos[..3 * TILE]);
            input[3 * TILE..6 * TILE].copy_from_slice(vel);
            input[6 * TILE..9 * TILE].copy_from_slice(acc);
            input[9 * TILE] = delta;
            let mut next = [0.0; 6 * TILE];
            // SAFETY: input and output are disjoint fixed-shape buffers.
            unsafe { mech_observe(input.as_ptr(), next.as_mut_ptr()) };
            for j in 0..3 {
                pos[j * TILE..(j + 1) * TILE]
                    .copy_from_slice(&next[2 * j * TILE..(2 * j + 1) * TILE]);
                vel[j * TILE..(j + 1) * TILE]
                    .copy_from_slice(&next[(2 * j + 1) * TILE..(2 * j + 2) * TILE]);
            }
        }
    }
    let mut result = vec![0.0; n * 3];
    for i in 0..n {
        for j in 0..3 {
            result[i * 3 + j] = p[i / TILE][j * TILE + i % TILE];
        }
    }
    result
}

fn main() {
    let args: Vec<_> = std::env::args().collect();
    let steps = args[1].parse().unwrap();
    let dt = args[2].parse().unwrap();
    let threads = args[3].parse().unwrap();
    let samples: usize = args[4].parse().unwrap();
    let mut data = Vec::new();
    io::stdin().read_to_end(&mut data).unwrap();
    assert_eq!(data.len() % 32, 0);
    let initial: Vec<_> = data
        .chunks_exact(8)
        .map(|b| f64::from_le_bytes(b.try_into().unwrap()))
        .collect();
    // Test invalid extents before the benchmark. Failure must not publish.
    let mut state = [1.0; 56];
    let stream = [0.0; 4 * TILE];
    for (turns, len, status) in [(0, 0, 0), (1, 31, 1), (usize::MAX, 32, 1)] {
        assert_eq!(
            unsafe { mech_stream(state.as_mut_ptr(), turns, stream.as_ptr(), len) },
            status
        );
        assert_eq!(state, [1.0; 56]);
    }
    let run = || simulate(black_box(&initial), steps, dt, threads);
    let start = Instant::now();
    let expected = run();
    let first = start.elapsed().as_secs_f64();
    let mut out = io::BufWriter::new(io::stdout().lock());
    if samples == 0 {
        out.write_all(&first.to_le_bytes()).unwrap();
    }
    for _ in 0..samples {
        let start = Instant::now();
        let actual = black_box(run());
        let seconds = start.elapsed().as_secs_f64();
        assert!(
            expected
                .iter()
                .zip(&actual)
                .all(|(x, y)| x.to_bits() == y.to_bits())
        );
        out.write_all(&seconds.to_le_bytes()).unwrap();
    }
    for v in expected {
        out.write_all(&v.to_le_bytes()).unwrap();
    }
}
