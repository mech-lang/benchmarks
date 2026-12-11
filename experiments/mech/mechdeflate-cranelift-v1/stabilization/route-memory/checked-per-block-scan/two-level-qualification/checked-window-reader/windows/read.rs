//! Consumer side of a prepared window. No page pointer survives the callback.
//! The live caller lends distinct, initialized numeric rows. A rejected
//! operation must leave every row and logical cursor unchanged.
use super::*;

pub(crate) struct Page<'p> {
    words: &'p [u64],
    base: usize,
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub(crate) struct Query {
    pub width: usize,
    pub distance: usize,
    pub literals: usize,
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub(crate) struct State {
    pub position: usize,
    pub tokens: usize,
    pub seen: usize,
}

impl Consumer<'_, '_> {
    pub(crate) fn prepared<R>(
        &mut self,
        input: &[u8],
        position: usize,
        f: impl FnOnce(Page<'_>) -> R,
    ) -> Option<R> {
        let index = position / CHUNK;
        self.with_page(input, index, |words| {
            f(Page {
                words,
                base: index * CHUNK,
            })
        })
    }
}

#[inline(always)]
fn half(words: &[u64], index: usize) -> usize {
    ((words[index / 4] >> ((index % 4) * 16)) & 65535) as usize
}

impl Page<'_> {
    #[inline]
    pub(crate) fn query(
        &self,
        position: usize,
        floor: usize,
        attempts: usize,
        through: usize,
    ) -> Option<Query> {
        let at = position.checked_sub(self.base)?;
        if at >= CHUNK || through != self.base + CHUNK || floor >= 65 {
            return None;
        }
        let record = self.words[at];
        let (bits, mask) = match attempts {
            35 => ((record >> 32) as u32, 31),
            17 if floor >= 4 => (record as u32, 127),
            _ => return None,
        };
        if bits >> 31 == 0 || floor < ((bits >> 24) & mask) as usize {
            return None;
        }
        let width = (bits & 511) as usize;
        let distance = ((bits >> 9) & 32767) as usize;
        if floor >= width {
            let literals = if attempts == 35 && bits & (1 << 30) != 0 {
                if distance < 2 || distance > CHUNK - at {
                    return None;
                }
                distance
            } else {
                1
            };
            return Some(Query {
                width: floor,
                distance: 0,
                literals,
            });
        }
        if distance == 0
            || !(3..=EXTENT).contains(&width)
            || (attempts == 35 && bits & (1 << 30) != 0)
        {
            return None;
        }
        Some(Query {
            width,
            distance,
            literals: 0,
        })
    }

    /// Install after the serial caller's ordinary epoch rebase. The two
    /// history banks correspond to exactly this aligned, complete fill.
    pub(crate) fn install(
        &self,
        start: usize,
        stop: usize,
        heads: &mut [u16],
        history: &mut [u16],
    ) -> bool {
        if start != self.base
            || stop != self.base + CHUNK
            || heads.len() != ROW
            || history.len() != ROW
        {
            return false;
        }
        let meta = self.words[HEAD_META];
        let snapshot = &self.words[CHUNK..HEAD_META];
        let patches = &snapshot[MAX_HEAD_PATCHES..ROW / 4];
        if meta != u64::MAX
            && (meta > MAX_HEAD_PATCHES as u64
                || (0..meta as usize).any(|i| half(patches, i) >= ROW / 4))
        {
            return false;
        }
        fn bank(words: &[u64]) -> &[u16] {
            // SAFETY: the producer writes native, initialized, aligned rows.
            // Each u64 contains exactly four contiguous u16 elements.
            unsafe { std::slice::from_raw_parts(words.as_ptr().cast(), words.len() * 4) }
        }
        if meta == u64::MAX {
            heads.copy_from_slice(bank(&snapshot[..ROW / 4]));
        } else {
            for i in 0..meta as usize {
                let at = 4 * half(patches, i);
                heads[at..at + 4].copy_from_slice(bank(&snapshot[i..i + 1]));
            }
        }
        let (long, short) = bank(&snapshot[ROW / 4..]).split_at(CHUNK);
        let a = start & 65535;
        let b = 65536 + (start & 32767);
        history[a..a + CHUNK].copy_from_slice(long);
        history[b..b + CHUNK].copy_from_slice(short);
        true
    }

    /// A complete group from the same primary floor can advance a fresh
    /// match query. Keep the next split, refill and token-limit checks in
    /// the original caller. No partial group may become visible.
    pub(crate) fn commit(
        &self,
        state: State,
        begin: usize,
        stop: usize,
        through: usize,
        floor: usize,
        tokens: &mut [u64],
        counts: &mut [u32],
    ) -> Option<State> {
        let at = state.position.checked_sub(self.base)?;
        if at >= CHUNK
            || begin > state.position
            || through != self.base + CHUNK
            || counts.len() < 320
            || self.words[at] & PACKET_FLAG == 0
            || self.words[PACKET_FLOOR] != floor as u64
        {
            return None;
        }
        let index = half(&self.words[PACKET_INDEX..PACKET_DATA], at).checked_sub(1)?;
        let (&header, tail) = self.words.get(PACKET_DATA + index..)?.split_first()?;
        let end = (header & 65535) as usize;
        let n = ((header >> 16) & 65535) as usize;
        let observations = ((header >> 32) & 65535) as usize;
        let used = (header >> 48) as usize;
        let size = state.tokens.checked_add(n)?;
        let seen = state.seen.checked_add(observations)?;
        if end <= at
            || end > CHUNK - EXTENT
            || self.base + end >= stop
            || !(4..=TOKENS_PER_PACKET).contains(&n)
            || !(1..=320).contains(&used)
            || size >= 50000
            || size > tokens.len()
            || tail.len() < n + used.div_ceil(2)
        {
            return None;
        }
        let (matches, updates) = tail.split_at(n);
        let mut cursor = at;
        let mut events = n;
        for &token in matches {
            let length = (token & 511) as usize;
            let pos = (token >> 25) as usize;
            let distance = (token >> 9) & 32767;
            if length < 3
                || length > EXTENT
                || distance == 0
                || pos < cursor
                || pos + length > end
                || (self.base + pos - begin) > (u64::MAX >> 25) as usize
            {
                return None;
            }
            events += pos - cursor;
            cursor = pos + length;
        }
        if cursor != end || events != observations {
            return None;
        }
        let update = |i: usize| (updates[i / 2] >> ((i % 2) * 32)) as u32;
        for i in 0..used {
            let word = update(i);
            if word & 511 >= 320 || word >> 9 == 0 {
                return None;
            }
        }
        for (dst, &token) in tokens[state.tokens..size].iter_mut().zip(matches) {
            let absolute = self.base + (token >> 25) as usize;
            *dst = (((absolute - begin) as u64) << 25) | (token & ((1 << 25) - 1));
        }
        for i in 0..used {
            let word = update(i);
            let cell = &mut counts[(word & 511) as usize];
            *cell = cell.wrapping_add(word >> 9);
        }
        Some(State {
            position: self.base + end,
            tokens: size,
            seen,
        })
    }
}

#[path = "inspect.rs"]
mod inspect;
