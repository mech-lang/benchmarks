//! Independent scalar replay of the frozen seek, defer and tally rules.
//! No producer callback or packet decoder participates in these calculations.
const ROW: usize = 98304;
const CHUNK: usize = 16384;
const WINDOW: usize = 32768;
pub struct History {
    pub heads: Vec<u16>,
    pub links: Vec<u16>,
}
impl History {
    pub fn new() -> Self {
        Self {
            heads: vec![0; ROW],
            links: vec![0; ROW],
        }
    }
    pub fn rebase(&mut self, begin: usize) {
        if begin % WINDOW == 0 {
            for v in &mut self.heads {
                *v = v.saturating_sub(WINDOW as u16);
            }
        }
    }
    pub fn fill(&mut self, input: &[u8], begin: usize) {
        let start = if begin == 0 {
            // The source reserves position zero in the two initial buckets.
            // No byte at offset zero is inserted through the regular hash.
            self.heads[0] = WINDOW as u16;
            self.heads[65536] = WINDOW as u16;
            1
        } else {
            self.rebase(begin);
            begin
        };
        for at in start..begin + CHUNK {
            let word = u32::from_le_bytes(input[at..at + 4].try_into().unwrap());
            let ordinal = (WINDOW | (at & (WINDOW - 1))) as u16;
            for (offset, key, bits) in [(0, word, 16), (65536, word & 0xffffff, 15)] {
                let h = offset + (key.wrapping_mul(506832829) >> (32 - bits)) as usize;
                let old = std::mem::replace(&mut self.heads[h], ordinal);
                self.links[offset + (at & ((1 << bits) - 1))] = ordinal.wrapping_sub(old);
            }
        }
    }

    pub fn query(&self, input: &[u8], pos: usize, floor: usize, attempts: usize) -> (usize, usize) {
        let mut width = floor;
        let mut chosen = 0;
        let mut distance = self.links[pos & 65535] as usize;
        let short = self.links[65536 + (pos & 32767)] as usize;
        if floor < 3
            && short < (if attempts == 35 { 8193 } else { 32768 })
            && input[pos..pos + 3] == input[pos - short..pos - short + 3]
        {
            width = 3;
            chosen = short;
        }
        if floor < 4 && short >= 32768 && pos >= WINDOW {
            return (width, chosen);
        }
        for _ in 0..attempts {
            if distance >= WINDOW || width >= 65 {
                break;
            }
            assert!(distance > 0);
            let prior = pos - distance;
            if input[pos..pos + 4] == input[prior..prior + 4] {
                let mut len = 4;
                while len < 258 && input[pos + len] == input[prior + len] {
                    len += 1
                }
                if len > width {
                    width = len;
                    chosen = distance
                }
            }
            distance += self.links[prior & 65535] as usize;
        }
        (width, chosen)
    }

    pub fn scan(
        &self,
        data: &[u8],
        start: usize,
        stop: usize,
        through: usize,
        begin: usize,
        floor: usize,
        tokens: &mut [u64],
        counts: &mut [u32],
    ) -> (usize, usize, usize) {
        let mut pos = start;
        let mut n = 0;
        let mut seen = 0;
        while pos < stop {
            let (mut len, mut distance) = self.query(data, pos, floor, 35);
            if distance == 0 || len == 3 && distance > 8192 {
                counts[data[pos] as usize] += 1;
                pos += 1;
                seen += 1;
                continue;
            }
            while len < 65 {
                let suffix = pos + len - 3;
                let gap = if len >= 4 && suffix < through {
                    self.links[suffix & 65535] as usize
                } else {
                    0
                };
                if gap >= WINDOW {
                    break;
                }
                let next_floor = if gap == 0 {
                    len - 1
                } else {
                    let weight =
                        (distance.leading_zeros() + 3).saturating_sub(gap.leading_zeros()) as usize;
                    (len - 1 + weight.div_ceil(4)).min(64)
                };
                let (w, d) = self.query(data, pos + 1, next_floor, 17);
                if d == 0
                    || w < len
                    || 4 * (w - len) + d.leading_zeros() as usize
                        <= distance.leading_zeros() as usize + 2
                {
                    break;
                }
                counts[data[pos] as usize] += 1;
                pos += 1;
                seen += 1;
                len = w;
                distance = d;
            }
            let length_slot = match len {
                3..=10 => len - 3,
                258 => 28,
                _ => {
                    let value = len - 3;
                    let shift = value.ilog2() - 2;
                    4 * (shift as usize + 1) + ((value >> shift) & 3)
                }
            };
            let d = distance - 1;
            let offset_slot = if d < 4 {
                d
            } else {
                let high = d.ilog2();
                (high as usize * 2) + ((d >> (high - 1)) & 1)
            };
            counts[257 + length_slot] += 1;
            counts[288 + offset_slot] += 1;
            tokens[n] = (((pos - begin) as u64) << 25) | ((distance as u64) << 9) | len as u64;
            n += 1;
            seen += 1;
            pos += len;
        }
        (pos, n, seen)
    }
}
