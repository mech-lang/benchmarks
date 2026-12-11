from pathlib import Path
import sys

original, root=map(Path,sys.argv[1:3])
mode=sys.argv[3]
history="sliding_history.rs"
groups="sliding_match_groups.rs"

def prepare(name, transforms):
    source=(original/name).read_text()
    for old, new in transforms:
        assert source.count(old)==1, old
        source=source.replace(old,new,1)
    (root/name).write_text(source)

pinned_old="""        self.pinned.take();
        let page = position / CHUNK;
        if !ptr::eq(source, self.input.as_ptr()) || len != self.input.len()
            || (page + 1).checked_mul(CHUNK) != Some(through)
        {
            return None;
        }
        let slot = self.page(page)?;
        let records = slot.words.get(HISTORY_WORDS..)?;
        let (&prepared_floor, index) = records.split_first()?;
        if floor == 0 || prepared_floor != floor {
            return None;
        }
        let index = index.as_ptr();
        self.pinned = Some(slot);
        Some(index)"""
pinned_new="""        let page = position / CHUNK;
        if !ptr::eq(source, self.input.as_ptr()) || len != self.input.len()
            || (page + 1).checked_mul(CHUNK) != Some(through)
        {
            self.pinned.take();
            return None;
        }
        if self.pinned.as_ref().and_then(|slot| slot.page) != Some(page) {
            self.pinned.take();
            self.pinned = self.page(page);
        }
        let slot = self.pinned.as_ref()?;
        let records = slot.words.get(HISTORY_WORDS..)?;
        let (&prepared_floor, index) = records.split_first()?;
        (floor != 0 && prepared_floor == floor).then(|| index.as_ptr())"""
history_changes=[]
group_changes=[]
if mode in ("hint","promote","fused","wide","lanes","spread","compact"):
    pinned_new=pinned_new.replace("        if self.pinned.as_ref()", """        if floor != self.floor_hint {
            self.floor_hint = floor;
            self.shared.floor_hint.store(floor as usize, Ordering::Relaxed);
        }
        if self.pinned.as_ref()""")
    history_changes=[
        ("    frontier: AtomicUsize,\n", "    frontier: AtomicUsize,\n    floor_hint: AtomicUsize,\n"),
        ("    pinned: Option<MutexGuard<'s, Slot<'a>>>,", "    pinned: Option<MutexGuard<'s, Slot<'a>>>,\n    floor_hint: u64,"),
        ("            pinned: None,\n", "            pinned: None,\n            floor_hint: 0,\n"),
        ("        frontier: AtomicUsize::new(0),\n", "        frontier: AtomicUsize::new(0),\n        floor_hint: AtomicUsize::new(0),\n"),
        ("                queries.prepare(data, links, begin, through, tokens, &mut page[HISTORY_WORDS..]);",
         "                let recent = shared.floor_hint.load(Ordering::Relaxed) as u64;\n                queries.prepare(data, links, begin, through, tokens, &mut page[HISTORY_WORDS..], recent);"),
    ]
    group_changes=[
        ("        page: &mut [u64],\n    ) -> Option<()> {", "        page: &mut [u64],\n        recent: u64,\n    ) -> Option<()> {"),
        ("        let floor = predicted_floor(bytes);", """        let sampled = predicted_floor(bytes);
        let floor = if sampled > 3 && (3..=9).contains(&recent) && sampled.abs_diff(recent) <= 1 {
            recent
        } else {
            sampled
        };"""),
    ]
if mode in ("promote","fused","wide","lanes","spread","compact"):
    marker, trial = group_changes[-1]
    group_changes[-1] = (marker, trial.replace(
        "sampled > 3 && (3..=9).contains(&recent) && sampled.abs_diff(recent) <= 1",
        "sampled > 3 && recent == sampled + 1",
    ))
if mode in ("fused","wide","lanes","spread","compact"):
    group_changes.append(("""        let update = |i: usize| (updates_raw[i / 2] >> ((i & 1) * 32)) as u32;
        if (0..updates).any(|i| {
            let word = update(i);
            let symbol = (word & WIDTH_MASK as u32) as usize;
            let count = word >> 9;
            count == 0 || frequencies.get(symbol).is_none_or(|&cell| cell > u32::MAX - count)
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
            *cell += word >> 9;
        }""","""        let update = |i: usize| (updates_raw[i / 2] >> ((i & 1) * 32)) as u32;
        for slot in 0..updates {
            let word = update(slot);
            let count = word >> 9;
            let next = frequencies.get_mut((word & 511) as usize).and_then(|cell| {
                let total = cell.checked_add(count)?;
                *cell = total;
                Some(())
            });
            if count == 0 || next.is_none() {
                // The earlier lanes all completed before this one. Undo
                // their additions before returning to the ordinary scan.
                for lane in 0..slot {
                    let applied = update(lane);
                    frequencies[(applied & 511) as usize] -= applied >> 9;
                }
                return None;
            }
        }
        // Rebasing the high field by a constant leaves both match fields untouched.
        let base = (self.base as u64).wrapping_sub(scan.begin as u64) << TOKEN_SHIFT;
        for (slot, &token) in tokens[state.tokens..size].iter_mut().zip(ready) {
            slot.write(token.wrapping_add(base));
        }"""))
if mode=="wide":
    group_changes.append(("const GROUP_SIZE: usize = 8;", "const GROUP_SIZE: usize = 16;"))
if mode in ("lanes","spread","compact"):
    original_update, fused = group_changes[-1]
    assert 'let update = |i: usize|' in fused
    old='        let update = |i: usize| (updates_raw[i / 2] >> ((i & 1) * 32)) as u32;'
    new='''        #[cfg(target_endian = "little")]
        let lane_words = {
            // SAFETY: each u64 initialized by the producer holds two
            // little-endian u32 tally lanes. The packet extent was checked
            // above, and the read-only u32 view has weaker alignment.
            unsafe { std::slice::from_raw_parts(updates_raw.as_ptr().cast::<u32>(), updates) }
        };
        #[cfg(target_endian = "little")]
        let update = |i: usize| lane_words[i];
        #[cfg(target_endian = "big")]
        let update = |i: usize| (updates_raw[i / 2] >> ((i & 1) * 32)) as u32;'''
    assert fused.count(old)==1
    group_changes[-1] = (original_update, fused.replace(old,new))
if mode in ("spread","compact"):
    group_changes.append(('''    for &byte in &data[..4096] {
        used[byte as usize] = true;
    }''','''    for part in data.chunks_exact(64) {
        for &byte in &part[..16] {
            used[byte as usize] = true;
        }
    }'''))
if mode=="compact":
    group_changes.append(("const GROUP_SIZE: usize = 8;", "const GROUP_SIZE: usize = 4;"))
assert mode in ("cache","hint","promote","fused","wide","lanes","spread","compact")
prepare(history,[(pinned_old,pinned_new)]+history_changes)
prepare(groups,group_changes)
