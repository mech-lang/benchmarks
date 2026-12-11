//! Page-local groups of complete matches and their literal/match counts.
use std::mem::MaybeUninit;

pub const PAGE: usize = 16_384;
pub const GUARD: usize = 623;
pub const ALPHABET: usize = 320;
const MATCH_CAP: usize = 50_000;
const GROUP_SIZE: usize = 8;
const MIN_GROUP: usize = 4;
const TOKEN_SHIFT: u32 = 25;
const WIDTH_MASK: u64 = 511;
const DISTANCE_MASK: u64 = 32767;
const MAX_WIDTH: usize = 258;

const INDEX_WORDS: usize = PAGE / 4;
const PAYLOAD_WORDS: usize = PAGE;
pub const WORDS: usize = 1 + INDEX_WORDS + PAYLOAD_WORDS;
const EDGES: [usize; 29] = [
    3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115,
    131, 163, 195, 227, 258,
];

const fn length_symbols() -> [u8; MAX_WIDTH + 1] {
    let mut symbols = [0; MAX_WIDTH + 1];
    let mut symbol = 0;
    let mut width = 3;
    while width <= MAX_WIDTH {
        if symbol + 1 < EDGES.len() && width == EDGES[symbol + 1] {
            symbol += 1;
        }
        symbols[width] = symbol as u8;
        width += 1;
    }
    symbols
}
const LENGTH: [u8; MAX_WIDTH + 1] = length_symbols();

#[derive(Clone, Copy)]
struct Match {
    at: usize,
    width: usize,
    distance: usize,
}
impl Match {
    fn symbols(self) -> [usize; 2] {
        let offset = self.distance - 1;
        let slot = if offset < 4 {
            offset
        } else {
            let high = offset.ilog2() as usize;
            2 * high + ((offset >> (high - 1)) & 1)
        };
        [257 + LENGTH[self.width] as usize, 288 + slot]
    }

    fn read(word: u64, position: usize, limit: usize) -> Option<Self> {
        let at = usize::try_from(word >> TOKEN_SHIFT).ok()?;
        let width = (word & WIDTH_MASK) as usize;
        let distance = ((word >> 9) & DISTANCE_MASK) as usize;
        ((position..limit).contains(&at)
            && (3..=MAX_WIDTH).contains(&width)
            && distance != 0
            && at.checked_add(width)? <= limit)
            .then_some(Self { at, width, distance })
    }
}

struct Tally {
    counts: [u16; ALPHABET],
    touched: [u16; ALPHABET],
    used: usize,
}
impl Tally {
    fn new() -> Self {
        Self {
            counts: [0; ALPHABET],
            touched: [0; ALPHABET],
            used: 0,
        }
    }

    fn add(&mut self, symbol: usize) {
        if self.counts[symbol] == 0 {
            self.touched[self.used] = symbol as u16;
            self.used += 1;
        }
        self.counts[symbol] += 1;
    }

    fn match_symbols(&mut self, matched: Match) {
        for symbol in matched.symbols() {
            self.add(symbol);
        }
    }

    fn encode(&mut self, output: &mut [u64]) {
        for (dst, symbols) in output.iter_mut().zip(self.touched[..self.used].chunks(2)) {
            let mut packed = 0;
            for (lane, &symbol) in symbols.iter().enumerate() {
                let count = std::mem::take(&mut self.counts[symbol as usize]);
                let update = u64::from(symbol) | (u64::from(count) << 9);
                packed |= update << (32 * lane);
            }
            *dst = packed;
        }
        self.used = 0;
    }
}

fn index_set(index: &mut [u64], offset: usize, value: u16) {
    let shift = 16 * (offset & 3);
    let word = &mut index[offset / 4];
    *word = (*word & !(65535 << shift)) | (u64::from(value) << shift);
}

fn index_get(index: &[u64], offset: usize) -> Option<usize> {
    let word = *index.get(offset / 4)?;
    (((word >> (16 * (offset & 3))) & 65535) as usize).checked_sub(1)
}

/// The token source is the original prepared scan for this exact page.
/// Store only complete groups whose last match ends in the agreed interior.
/// The published floor is written only after the packet indexes are ready.
pub fn prepare(page: &mut [u64], bytes: &[u8], tokens: &[u64], floor: u64) -> Option<usize> {
    let (ready, records) = page.split_first_mut()?;
    *ready = 0;
    if records.len() != WORDS - 1 || bytes.len() != PAGE || !(1..=65).contains(&floor) {
        return None;
    }
    let (index, payload) = records.split_at_mut(INDEX_WORDS);
    index.fill(0);
    let mut cursor = 0;
    let mut write = 0usize;
    let mut groups = 0;
    let mut tally = Tally::new();
    let interior = PAGE - GUARD;

    for tokens in tokens.chunks(GROUP_SIZE) {
        let last = *tokens.last()?;
        let end = usize::try_from(last >> TOKEN_SHIFT).ok()?
            .checked_add((last & WIDTH_MASK) as usize)?;
        if tokens.len() < MIN_GROUP || end > interior {
            break;
        }
        let first = cursor;
        let mut observations = tokens.len();
        let ptr = u16::try_from(write + 1).ok()?;
        for &word in tokens {
            index_set(index, cursor, ptr);
            let matched = Match::read(word, cursor, end)?;
            let literals = bytes.get(cursor..matched.at)?;
            for &byte in literals {
                tally.add(byte as usize);
            }
            observations += literals.len();
            tally.match_symbols(matched);
            cursor = matched.at + matched.width;
        }
        let count = tally.used;
        let words = 2 + tokens.len() + count.div_ceil(2);
        let output = payload.get_mut(write..write.checked_add(words)?)?;
        output[0] = cursor as u64
            | ((tokens.len() as u64) << 16)
            | ((observations as u64) << 32)
            | ((count as u64) << 48);
        output[1] = first as u64;
        output[2..2 + tokens.len()].copy_from_slice(tokens);
        tally.encode(&mut output[2 + tokens.len()..]);
        write += words;
        groups += 1;
    }
    *ready = floor;
    Some(groups)
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct State {
    pub position: usize,
    pub tokens: usize,
    pub observations: u64,
}

pub struct Scan {
    pub begin: usize,
    pub stop: usize,
    pub indexed_through: usize,
    pub floor: u64,
}

pub struct PageView<'a> {
    base: usize,
    index: &'a [u64],
    payload: &'a [u64],
    bytes: &'a [u8],
}

impl<'a> PageView<'a> {
    pub fn at(page: &'a [u64], bytes: &'a [u8], base: usize, scan: &Scan) -> Option<Self> {
        let (floor, records) = page.split_first()?;
        if *floor == 0 || *floor != scan.floor || base % PAGE != 0
            || base.checked_add(PAGE)? != scan.indexed_through
            || records.len() != WORDS - 1
            || bytes.len() != PAGE
        {
            return None;
        }
        let (index, payload) = records.split_at(INDEX_WORDS);
        Some(Self { base, index, payload, bytes })
    }

    /// Consume adjacent ready groups up to the current scan boundary. A missed
    /// group leaves both rows and the cursor as they were after the last group.
    /// When no group is ready, no initialization or tally changes occur.
    pub fn consume(
        &self,
        scan: &Scan,
        mut state: State,
        tokens: &mut [MaybeUninit<u64>],
        frequencies: &mut [u32],
    ) -> Option<State> {
        if frequencies.len() != ALPHABET || scan.begin > state.position {
            return None;
        }
        let start = state.position;
        while let Some(next) = self.one(scan, state, tokens, frequencies) {
            state = next;
        }
        (state.position != start).then_some(state)
    }

    fn one(
        &self,
        scan: &Scan,
        state: State,
        tokens: &mut [MaybeUninit<u64>],
        frequencies: &mut [u32],
    ) -> Option<State> {
        let offset = state.position.checked_sub(self.base)?;
        let start = index_get(self.index, offset)?;
        let [header, first, tail @ ..] = self.payload.get(start..)? else {
            return None;
        };
        let first = usize::try_from(*first).ok()?;
        let end = (header & 65535) as usize;
        let n = ((header >> 16) & 65535) as usize;
        let seen = ((header >> 32) & 65535) as u64;
        let updates = (header >> 48) as usize;
        if first > offset
            || end <= offset
            || end > PAGE - GUARD
            || !(MIN_GROUP..=GROUP_SIZE).contains(&n)
            || !(1..=ALPHABET).contains(&updates)
            || tail.len() < n + updates.div_ceil(2)
        {
            return None;
        }
        let room = tokens.len().min(MATCH_CAP - 1).checked_sub(state.tokens)?;
        let stop = scan.stop.checked_sub(self.base)?;
        let (words, updates_raw) = tail.split_at(n);
        let (skip, take, reached, added) = if offset == first && n <= room && end < stop {
            // Publication established the complete token chain and its count.
            (0, n, end, seen)
        } else {
            let mut cursor = first;
            let mut observations = 0;
            let mut prefix = None;
            let mut included = None;
            for (ordinal, &token) in words.iter().enumerate() {
                if cursor == offset {
                    prefix = Some((ordinal, observations));
                }
                let matched = Match::read(token, cursor, end)?;
                observations += 1 + (matched.at - cursor) as u64;
                cursor = matched.at + matched.width;
                if let Some((skip, _)) = prefix
                    && ordinal - skip < room
                    && cursor < stop
                {
                    included = Some((ordinal + 1, cursor, observations));
                }
            }
            if cursor != end || seen != observations {
                return None;
            }
            let (skip, previous) = prefix?;
            let (take, reached, through) = included?;
            (skip, take, reached, through - previous)
        };
        let ready = &words[skip..take];
        let size = state.tokens.checked_add(ready.len())?;
        let finish = self.base.checked_add(reached)?;
        if finish.checked_sub(scan.begin)? > (u64::MAX >> TOKEN_SHIFT) as usize {
            return None;
        }
        let observations = state.observations.checked_add(added)?;
        let update = |i: usize| (updates_raw[i / 2] >> ((i & 1) * 32)) as u32;
        if (0..updates).any(|i| {
            let word = update(i);
            (word & 511) as usize >= ALPHABET || word >> 9 == 0
        }) {
            return None;
        }
        // Rebasing the high field by a constant leaves both match fields untouched.
        let base = (self.base as u64).wrapping_sub(scan.begin as u64) << TOKEN_SHIFT;
        for (slot, &token) in tokens[state.tokens..size].iter_mut().zip(ready) {
            slot.write(token.wrapping_add(base));
        }
        for slot in 0..updates {
            let word = update(slot);
            let cell = &mut frequencies[(word & 511) as usize];
            *cell = cell.wrapping_add(word >> 9);
        }
        // Remove any portion already observed by the parser and any
        // suffix that reaches the current phase or token boundary.
        let mut remove = |mut cursor, words: &[u64]| {
            for &token in words {
                let matched = Match::read(token, cursor, end).expect("validated packet match");
                for &byte in &self.bytes[cursor..matched.at] {
                    let cell = &mut frequencies[byte as usize];
                    *cell = cell.wrapping_sub(1);
                }
                for symbol in matched.symbols() {
                    let cell = &mut frequencies[symbol];
                    *cell = cell.wrapping_sub(1);
                }
                cursor = matched.at + matched.width;
            }
        };
        remove(first,&words[..skip]);
        remove(reached,&words[take..]);
        Some(State { position: finish, tokens: size, observations })
    }
}
