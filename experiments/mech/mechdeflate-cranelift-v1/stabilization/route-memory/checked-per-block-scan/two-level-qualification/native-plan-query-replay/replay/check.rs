
#[path = "../serial.rs"]
mod serial;

use std::{env, fs, path::Path, time::Instant};

const PAGE: usize = 16384;
const ROW: usize = 98304;
const LOOKAHEAD: usize = 258;

#[repr(C)]
struct Status {
    code: u64,
    origin: u64,
}
unsafe extern "C" {
    fn mech_probe_primary(input: *const u64, output: *mut u64) -> Status;
    fn mech_probe_lazy(input: *const u64, output: *mut u64) -> Status;
    fn window_scan(data: usize, links: usize, counts: usize, words: usize, args: usize);
}


fn fields(data: &[u8], links: &[u16], through: usize, position: usize) -> [u64; 16] {
    assert_eq!(links.len(), ROW);
    let length = data.len() as u64;
    let row = ROW as u64;
    [
        data.as_ptr() as u64, length, length, 1, length, 0,
        links.as_ptr() as u64, row, row, 1, row, 0,
        through as u64, position as u64, 0, 0,
    ]
}

#[inline]
fn next_match(data: &[u8], links: &[u16], mut position: usize, through: usize, floor: u64)
    -> (usize, u64)
{
    let stop = through - LOOKAHEAD;
    // This is the complete portion of an actual prepared page. Both
    // captured source regions have only immutable byte and U16 row loans.
    assert!(through % PAGE == 0 && through <= data.len());
    assert!((through - PAGE..stop).contains(&position) && position >= 32_768);
    let mut args = fields(data, links, through, position);
    args[14] = floor;
    let mut word = 0;
    while position < stop {
        args[13] = position as u64;
        let status = unsafe { mech_probe_primary(args.as_ptr(), &mut word) };
        assert_eq!((status.code, status.origin), (0, 0));
        let width = word >> 16;
        let distance = word & 65535;
        if distance != 0 && !(width == 3 && distance > 8192) {
            while position < stop {
                args[13] = position as u64;
                args[14] = word >> 16;
                args[15] = word & 65535;
                let mut next = 0;
                let status = unsafe { mech_probe_lazy(args.as_ptr(), &mut next) };
                assert_eq!((status.code, status.origin), (0, 0));
                let next_width = next >> 16;
                let next_distance = next & 65535;
                if next_width < args[14]
                    || next_distance == 0
                    || 4 * (next_width - args[14]) + u64::from(next_distance.leading_zeros())
                        <= u64::from(args[15].leading_zeros()) + 2
                {
                    return (position, word);
                }
                position += 1;
                word = next;
            }
            return (position, 0);
        }
        position += 1;
    }
    (position, 0)
}

fn selected_tokens(
    data: &[u8], links: &[u16], begin: usize, through: usize, floor: u64, tokens: &mut Vec<u64>,
) {
    let mut position = begin;
    let stop = through - LOOKAHEAD;
    while position < stop {
        let (at, word) = next_match(data, links, position, through, floor);
        assert!((position..=stop).contains(&at));
        if word == 0 {
            assert_eq!(at, stop);
            break;
        }
        let width = (word >> 16) as usize;
        let distance = word & 65535;
        assert!((3..=258).contains(&width));
        assert!((1..32768).contains(&distance));
        let end = at + width;
        if end > stop {
            break;
        }
        tokens.push(((at - begin) as u64) << 25 | distance << 9 | width as u64);
        position = end;
    }
}

struct Prior {
    counts: [u32; 320],
    lengths: [u8; 259],
    records: Box<[u64]>,
    tokens: Box<[u64]>,
}
impl Prior {
    fn new() -> Self {
        let edges = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51,
            59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
        let mut lengths = [0; 259];
        for (symbol, &first) in edges.iter().enumerate() {
            let stop = edges.get(symbol + 1).copied().unwrap_or(lengths.len());
            lengths[first..stop].fill(symbol as u8);
        }
        Self {
            counts: [0; 320], lengths, records: vec![0; PAGE].into_boxed_slice(),
            tokens: vec![0; PAGE].into_boxed_slice(),
        }
    }

    fn scan(&mut self, data: &[u8], links: &[u16], begin: usize, end: usize, floor: u64) -> usize {
        self.counts.fill(0);
        self.records.fill(0);
        let mut args = [
            begin as u64, (end - 1) as u64, end as u64, begin as u64, floor, PAGE as u64,
            self.lengths.as_ptr() as u64, 0, 0, 0, 0, 0, 0, self.records.as_mut_ptr() as u64,
        ];
        // The pinned earlier producer gets the same complete page and fixed row
        // sizes recorded by its worker harness.
        unsafe {
            window_scan(data.as_ptr() as usize, links.as_ptr() as usize,
                self.counts.as_mut_ptr() as usize, self.tokens.as_mut_ptr() as usize,
                args.as_mut_ptr() as usize);
        }
        args[8] as usize
    }
}

fn check(data: &[u8]) -> (usize, usize, u128, u128) {
    let mut oracle = serial::History::new();
    let total_pages = (data.len() - LOOKAHEAD) / PAGE;
    let mut selected = Vec::with_capacity(PAGE / 3);
    let mut prior = Prior::new();
    let mut compared = 0;
    let mut selected_elapsed = 0;
    let mut prior_elapsed = 0;
    oracle.fill(data, 0);
    oracle.fill(data, PAGE);
    for page in 2..total_pages {
        let begin = page * PAGE;
        let through = begin + PAGE;
        let floor = estimate(data, begin);
        oracle.fill(data, begin);
        selected.clear();
        let mut a = 0;
        let mut b = 0;
        let mut select = || {
            let start = Instant::now();
            selected_tokens(data, &oracle.links, begin, through, floor, &mut selected);
            a = start.elapsed().as_nanos();
        };
        let mut previous = || {
            let start = Instant::now();
            let size = prior.scan(data, &oracle.links, begin, through, floor);
            b = start.elapsed().as_nanos();
            size
        };
        let size = if page % 2 == 0 {
            select();
            previous()
        } else {
            let size = previous();
            select();
            size
        };
        selected_elapsed += a;
        prior_elapsed += b;
        let expected = &prior.tokens[..size];
        let complete = expected.iter().take_while(|&&token|
            (token >> 25) as usize + (token & 511) as usize <= PAGE - LOOKAHEAD).count();
        if selected.as_slice() != &expected[..complete] {
            let index = selected.iter().zip(expected).position(|(a,b)| a != b);
            panic!("page {page}, floor {floor}, first mismatch {index:?}, {} actual {complete} expected",
                selected.len());
        }
        compared += complete;
    }
    (total_pages - 2, compared, selected_elapsed, prior_elapsed)
}

fn main() {
    println!("file\tpages\ttokens\tsource_ns\tprior_ns");
    for arg in env::args().skip(1) {
        let file = Path::new(&arg);
        let data = fs::read(file).unwrap();
        let (pages, tokens, source, prior) = check(&data);
        println!("{}\t{pages}\t{tokens}\t{source}\t{prior}", file.file_name().unwrap().to_str().unwrap());
    }
}
fn estimate(data: &[u8], start: usize) -> u64 {
    let mut used = [false; 256];
    for &value in &data[start..start + 4096] {
        used[value as usize] = true;
    }
    match used.iter().filter(|&&seen| seen).count() {
        0..=5 => 8,
        6..=7 => 7,
        8..=9 => 6,
        10..=15 => 5,
        16..=44 => 4,
        45..=79 => 3,
        _ => 2,
    }
}
