// CPU schedule for two Mech matrix products and four Mech row kernels.
// Only data layout and scheduling live here. Time packing and all scratch.
use std::io::{Read, Write};
use std::time::Instant;

const TILE: usize = 8;
include!("products.rs");
unsafe extern "C" {
    fn mech_peak(src: *const f32, n: usize, seed: f32, dst: *mut f32) -> f32;
    fn mech_weight(src: *const f32, n: usize, seed: f32, dst: *mut f32) -> f32;
    fn mech_sum(src: *const f32, n: usize, seed: f32, dst: *mut f32) -> f32;
    fn mech_normalize(src: *const f32, n: usize, seed: f32, dst: *mut f32) -> f32;
}

fn panel(x: &[f32], rows: usize, columns: usize, transpose: bool) -> Vec<f32> {
    assert_eq!(x.len(), rows * columns);
    let (outer, depth) = if transpose {
        (columns, rows)
    } else {
        (rows, columns)
    };
    let mut out = vec![0.; outer.next_multiple_of(TILE) * depth];
    for i in 0..outer {
        for k in 0..depth {
            out[(i / TILE * depth + k) * TILE + i % TILE] = if transpose {
                x[k * columns + i]
            } else {
                x[i * columns + k]
            };
        }
    }
    out
}

fn run(input: &[f32]) -> Vec<f32> {
    let (q, rest) = input.split_at(N * D);
    let (k, v) = rest.split_at(N * D);
    let queries = panel(q, N, D, false);
    let keys = panel(k, N, D, false);
    let values = panel(v, N, D, true);
    let mut result = vec![0.; N * D];
    let mut rows = vec![0.; TILE * N];
    let mut weights = vec![0.; TILE * N];
    let mut tile = [0.; TILE * TILE];
    for (block, query) in queries.chunks_exact(TILE * D).enumerate() {
        let first = block * TILE;
        let active = TILE.min(N - first);
        for (j, key) in keys.chunks_exact(TILE * D).enumerate() {
            // SAFETY: the two panels cover exactly the inner dimension D,
            // and the fixed tile holds all 64 outputs, including fringe lanes.
            unsafe { scores(query.as_ptr(), key.as_ptr(), tile.as_mut_ptr()) };
            for c in 0..TILE.min(N - j * TILE) {
                for r in 0..active {
                    rows[r * N + j * TILE + c] = tile[c * TILE + r];
                }
            }
        }
        for (r, row) in rows.chunks_exact_mut(N).take(active).enumerate() {
            // SAFETY: all N live entries are initialized. Map entries support
            // exact in-place writes and the folds never dereference dst.
            let p = row.as_mut_ptr();
            unsafe {
                let peak = mech_peak(p, N, row[0], std::ptr::null_mut());
                mech_weight(p, N, peak, p);
                let total = mech_sum(p, N, 0., std::ptr::null_mut());
                mech_normalize(p, N, total, p);
            }
            for (j, &x) in row.iter().enumerate() {
                weights[j * TILE + r] = x;
            }
        }
        for (j, v) in values.chunks_exact(TILE * N).enumerate() {
            // SAFETY: both panels are TILE*N, every output is initialized,
            // and only live query rows and value columns are published.
            unsafe { weighted(weights.as_ptr(), v.as_ptr(), tile.as_mut_ptr()) };
            for c in 0..TILE.min(D - j * TILE) {
                for r in 0..active {
                    result[(first + r) * D + j * TILE + c] = tile[c * TILE + r];
                }
            }
        }
    }
    result
}

fn main() {
    let samples: usize = std::env::args().nth(1).unwrap().parse().unwrap();
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    assert_eq!(data.len(), 3 * N * D * 4);
    let input: Vec<_> = data
        .chunks_exact(4)
        .map(|x| f32::from_le_bytes(x.try_into().unwrap()))
        .collect();
    let mut out = std::io::BufWriter::new(std::io::stdout().lock());
    let mut result = run(&input);
    for _ in 0..samples {
        let start = Instant::now();
        let actual = run(&input);
        let elapsed = start.elapsed().as_secs_f64();
        assert_eq!(actual, result);
        out.write_all(&elapsed.to_le_bytes()).unwrap();
        result = actual;
    }
    for x in result {
        out.write_all(&x.to_le_bytes()).unwrap();
    }
}
