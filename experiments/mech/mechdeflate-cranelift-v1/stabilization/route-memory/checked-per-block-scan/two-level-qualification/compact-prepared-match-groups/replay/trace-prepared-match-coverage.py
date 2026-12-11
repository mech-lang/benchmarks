from pathlib import Path
import sys

p=Path(sys.argv[1])
source=p.read_text()

def replace(before, after):
    global source
    assert source.count(before) == 1, before
    source=source.replace(before, after, 1)

replace("struct Consumer<'s, 'a> {", """#[derive(Default)]
struct Coverage {
    pins: Vec<(usize, usize, u64, i64)>,
    applied: Cell<(usize, usize, usize)>,
}

struct Consumer<'s, 'a> {""")
replace("    pinned: Option<MutexGuard<'s, Slot<'a>>>,\n}",
        "    pinned: Option<MutexGuard<'s, Slot<'a>>>,\n    coverage: Coverage,\n}")
replace("""        {
            return None;
        }
        let slot = self.page(page)?;
        let records = slot.words.get(HISTORY_WORDS..)?;
        let (&prepared_floor, index) = records.split_first()?;
        if floor == 0 || prepared_floor != floor {""",
        """        {
            self.coverage.pins.push((position, through, floor, -2));
            return None;
        }
        let Some(slot) = self.page(page) else {
            self.coverage.pins.push((position, through, floor, -1));
            return None;
        };
        let records = slot.words.get(HISTORY_WORDS..)?;
        let (&prepared_floor, index) = records.split_first()?;
        self.coverage.pins.push((position, through, floor, prepared_floor as i64));
        if floor == 0 || prepared_floor != floor {""")
replace("""        let answer = consume(&mut Consumer {
            shared,
            input: data,
            pinned: None,
        });""", """        let answer = {
            let mut consumer = Consumer { shared, input: data, pinned: None, coverage: Coverage::default() };
            let result = consume(&mut consumer);
            if queries.is_some() {
                eprintln!("prepared-coverage {} {:?} {:?}", data.len(), consumer.coverage.applied.get(), consumer.coverage.pins);
            }
            result
        };""")
replace("""    view.consume(&scan, state, tokens, counts)
}""", """    let next = view.consume(&scan, state, tokens, counts)?;
    let (calls, bytes, tokens) = consumer.coverage.applied.get();
    consumer.coverage.applied.set((calls + 1, bytes + next.position - state.position, tokens + next.tokens - state.tokens));
    Some(next)
}""")
p.write_text(source)
