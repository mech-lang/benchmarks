use arrayvec::ArrayVec;
const NODE_BYTES: usize = 24;
const MAX_NODES: usize = 2048;
fn word(bytes: &[u8], at: usize) -> u64 {
    u64::from_le_bytes(bytes[at..at + 8].try_into().unwrap())
}
#[repr(u64)]
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum Op {
    Constant = 0,
    RowLength = 1,
    Add = 2,
    Multiply = 3,
    Minimum = 4,
    Maximum = 5,
    FloorDivide = 6,
    SaturatingSubtract = 7,
}

impl Op {
    fn decode(value: u64) -> Option<Self> {
        Some(match value {
            0 => Self::Constant,
            1 => Self::RowLength,
            2 => Self::Add,
            3 => Self::Multiply,
            4 => Self::Minimum,
            5 => Self::Maximum,
            6 => Self::FloorDivide,
            7 => Self::SaturatingSubtract,
            _ => return None,
        })
    }

    fn references(self) -> usize {
        match self {
            Self::Constant | Self::RowLength => 0,
            Self::FloorDivide | Self::SaturatingSubtract => 1,
            Self::Add | Self::Multiply | Self::Minimum | Self::Maximum => 2,
        }
    }

    fn evaluate(self, left: u64, right: u64) -> Option<u64> {
        match self {
            Self::Add => left.checked_add(right),
            Self::Multiply => left.checked_mul(right),
            Self::Minimum => Some(left.min(right)),
            Self::Maximum => Some(left.max(right)),
            Self::FloorDivide => left.checked_div(right),
            Self::SaturatingSubtract => Some(left.saturating_sub(right)),
            Self::Constant | Self::RowLength => None,
        }
    }
}

#[inline(never)]
fn reference(nodes: &[u8], rows: [u64; 2]) -> Option<u64> {
        let mut values = ArrayVec::<u64, MAX_NODES>::new();
        for bytes in nodes.chunks_exact(NODE_BYTES) {
            let op = Op::decode(word(bytes, 0))?;
            let left = word(bytes, 8);
            let right = word(bytes, 16);
            let previous = |at: u64| values.get(usize::try_from(at).ok()?).copied();
            let result = match op {
                Op::Constant => left,
                Op::RowLength => rows[left as usize],
                _ => {
                    let right = if op.references() == 2 {
                        previous(right)?
                    } else {
                        right
                    };
                    op.evaluate(previous(left)?, right)?
                }
            };
            values.try_push(result).ok()?;
        }
        values.last().copied()
    }
#[inline(never)]
fn direct(nodes: &[u8], rows: [u64; 2]) -> Option<u64> {
    let mut values = ArrayVec::<u64, MAX_NODES>::new();
    for bytes in nodes.chunks_exact(NODE_BYTES) {
        let left = word(bytes, 8);
        let right = word(bytes, 16);
        let value = |index| values[index as usize];
        let result = match Op::decode(word(bytes, 0))? {
            Op::Constant => left,
            Op::RowLength => rows[left as usize],
            Op::Add => value(left).checked_add(value(right))?,
            Op::Multiply => value(left).checked_mul(value(right))?,
            Op::Minimum => value(left).min(value(right)),
            Op::Maximum => value(left).max(value(right)),
            Op::FloorDivide => value(left) / right,
            Op::SaturatingSubtract => value(left).saturating_sub(right),
        };
        values.push(result);
    }
    values.last().copied()
}

#[inline(never)]
fn indexed<const CHECKED: bool>(nodes: &[u8], rows: [u64; 2]) -> Option<u64> {
    use std::mem::MaybeUninit;
    let mut values = [MaybeUninit::<u64>::uninit(); MAX_NODES];
    for (index, bytes) in nodes.chunks_exact(NODE_BYTES).enumerate() {
        let left = word(bytes, 8);
        let right = word(bytes, 16);
        // The harness validates that all references precede their node.
        let value = |at| unsafe { values.get_unchecked(at as usize).assume_init_read() };
        let result = match Op::decode(word(bytes, 0))? {
            Op::Constant => left,
            Op::RowLength => rows[left as usize],
            Op::Add => {
                let (a, b): (u64, u64) = (value(left), value(right));
                if CHECKED { a.checked_add(b)? } else { a.wrapping_add(b) }
            }
            Op::Multiply => {
                let (a, b): (u64, u64) = (value(left), value(right));
                if CHECKED { a.checked_mul(b)? } else { a.wrapping_mul(b) }
            }
            Op::Minimum => value(left).min(value(right)),
            Op::Maximum => value(left).max(value(right)),
            Op::FloorDivide => value(left) / right,
            Op::SaturatingSubtract => value(left).saturating_sub(right),
        };
        values[index].write(result);
    }
    // The harness validates a nonempty DAG of at most MAX_NODES.
    Some(unsafe { values[nodes.len() / NODE_BYTES - 1].assume_init_read() })
}

fn main() {
    use std::{hint::black_box, time::Instant};
    let cases: [[u64; 2]; 16] = [
        [0, 0], [1, 0], [8, 0], [31, 0], [32, 0], [256, 0],
        [1024, 5], [4096, 1], [32768, 3], [65536, 17], [1048576, 5],
        [8474240, 0], [38489229, 0], [1u64 << 26, 0],
        [1u64 << 32, 10], [u64::MAX - 1, u64::MAX - 5],
    ];
    let versions: [(&str, fn(&[u8], [u64; 2]) -> Option<u64>); 4] = [
        ("published", reference), ("direct", direct), ("indexed-checked", indexed::<true>),
        ("indexed-proved", indexed::<false>),
    ];
    for (level, nodes) in [(6, &include_bytes!("level6.nodes")[..]), (12, &include_bytes!("level12.nodes")[..])] {
        assert!((1..=MAX_NODES).contains(&(nodes.len() / NODE_BYTES)));
        for (index, bytes) in nodes.chunks_exact(NODE_BYTES).enumerate() {
            let op = Op::decode(word(bytes, 0)).unwrap();
            let operands = [word(bytes, 8), word(bytes, 16)];
            assert!(operands[..op.references()].iter().all(|&node| node < index as u64));
            assert!(op != Op::RowLength || operands[0] < 2);
            assert!(op != Op::FloorDivide || operands[1] != 0);
        }
        let upper = [1u64 << 26; 2];
        println!("level {level}, {count} nodes, simultaneous 64 MiB bounds {upper_work:?}",
                 count=nodes.len()/NODE_BYTES, upper_work=reference(nodes,upper));
        assert!(reference(nodes,upper).is_some());
        for rows in cases {
            let expected = reference(nodes, rows);
            assert_eq!(direct(nodes, rows), expected);
            assert_eq!(indexed::<true>(nodes, rows), expected);
            if rows[0]<=upper[0] && rows[1]<=upper[1] {
                assert_eq!(indexed::<false>(nodes, rows), expected);
            }
        }
        for round in 0..4 {
            for actor in 0..versions.len() {
                let (name, evaluate) = versions[(actor+round) % versions.len()];
                let mut accum = 0u64;
                let start = Instant::now();
                for repeat in 0..1200 {
                    let rows = black_box(cases[repeat%14]);
                    accum ^= evaluate(black_box(nodes), rows).unwrap();
                }
                let elapsed = start.elapsed().as_nanos();
                println!("{round} {name} {:.1} ns {:016x}",elapsed as f64/1200.0,black_box(accum));
            }
        }
    }
}
