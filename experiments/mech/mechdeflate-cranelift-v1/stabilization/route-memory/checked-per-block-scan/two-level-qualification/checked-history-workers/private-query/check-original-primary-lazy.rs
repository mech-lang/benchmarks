
mod serial;

use std::{env, fs, path::Path};

const PAGE: usize = 16384;
const WINDOW: usize = 32768;
const ROW: usize = 98304;

#[repr(C)]
struct ResultPair {
    status: u64,
    origin: u64,
}

unsafe extern "C" {
    fn mech_compact_closed_v1(input: *const u64, output: *mut u64) -> ResultPair;
}

fn query(data: &[u8], links: &[u16], pos: usize, end: usize, floor: usize, attempts: usize) -> u64 {
    assert_eq!(links.len(), ROW);
    let row = ROW as u64;
    let length = data.len() as u64;
    let args = [
        data.as_ptr() as u64, length, length, 1, length, 0,
        links.as_ptr() as u64, row, row, 1, row, 0,
        pos as u64, end as u64, floor as u64, attempts as u64,
    ];
    let mut result = 0;
    // SAFETY: the diagnostic metadata supplies this exact read-only packet.
    // The source wrapper checks the complete input window before searching.
    let status = unsafe { mech_compact_closed_v1(args.as_ptr(), &mut result) };
    assert_eq!((status.status, status.origin), (0, 0));
    result
}

fn check(data: &[u8]) -> usize {
    let mut oracle = serial::History::new();
    assert_eq!(query(data, &oracle.links, 0, PAGE, 2, 35), 0);
    assert_eq!(query(data, &oracle.links, WINDOW, WINDOW, 2, 35), 0);
    assert_eq!(query(data, &oracle.links, WINDOW, WINDOW + PAGE, 65, 17), 0);
    assert_eq!(query(data, &oracle.links, data.len() - 257, data.len(), 2, 17), 0);

    assert_eq!(query(data, &oracle.links, WINDOW, WINDOW + PAGE, 4, 18), 0);
    let mut cases = 0;
    for tile in 0..(data.len() - 258) / PAGE {
        let base = tile * PAGE;
        oracle.fill(data, base);
        if base < WINDOW || tile % 4 != 0 {
            continue;
        }
        for offset in (tile % 509..PAGE).step_by(509).chain([0, 1, PAGE - 1]) {
            let pos = base + offset;
            for floor in [2, 3, 4, 8, 17, 32, 64] {
                for attempts in [35,17] {
                    let result = query(data, &oracle.links, pos, base + PAGE, floor, attempts);
                    let observed = ((result >> 16) as usize, (result & 65535) as usize);
                    let expected = oracle.query(data, pos, floor, attempts);
                    assert_eq!(observed, expected, "position {pos}, floor {floor}, attempts {attempts}");
                    cases += 1;
                }
            }
        }
    }
    cases
}

fn main() {
    for path in env::args().skip(1) {
        let path = Path::new(&path);
        println!(
            "{} {}",
            path.file_name().unwrap().to_str().unwrap(),
            check(&fs::read(path).unwrap())
        );
    }
}
