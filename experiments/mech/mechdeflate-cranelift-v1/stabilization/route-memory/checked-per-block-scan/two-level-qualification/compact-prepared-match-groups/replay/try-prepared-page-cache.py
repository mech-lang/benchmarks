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
if mode=="hint":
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
assert mode in ("cache","hint")
prepare(history,[(pinned_old,pinned_new)]+history_changes)
prepare(groups,group_changes)
