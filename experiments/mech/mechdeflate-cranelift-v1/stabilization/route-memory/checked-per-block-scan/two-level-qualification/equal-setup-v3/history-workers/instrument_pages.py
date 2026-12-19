"""Add accounting to a private copy of sliding_history.rs for an untimed run."""
import sys
from pathlib import Path

path = Path(sys.argv[1])
data = path.read_text()


def replace(needle, replacement):
    global data
    if data.count(needle) != 1:
        raise ValueError(needle)
    data = data.replace(needle, replacement)


# Each distinct completed slot publication starts in state 0. A slot can
# receive a matching and a mismatching request within the same page.
replace("    page: Option<usize>,\n    words:", "    page: Option<usize>,\n    seen: u8,\n    words:")
replace("                page: None,", "                page: None,\n                seen: 0,")
replace("            slot.page = None;", "            slot.page = None;\n            slot.seen = 0;")
replace("struct Shared<'a> {", """struct Shared<'a> {
    histogram: [AtomicUsize; 7],""")
replace("    let shared = Shared {", """    let shared = Shared {
        histogram: std::array::from_fn(|_| AtomicUsize::new(0)),""")
replace("            slot.page = Some(index);", """            if queries.is_some() {
                let prepared = page[layout.words()] != 0;
                shared.histogram[usize::from(!prepared)].fetch_add(1, Ordering::Relaxed);
            }
            slot.page = Some(index);""")
replace("        let slot = self.pinned.as_ref()?;", """        let Some(slot) = self.pinned.as_mut() else {
            self.shared.histogram[2].fetch_add(1, Ordering::Relaxed);
            return None;
        };
        let slot = &mut **slot;""")
replace("        (floor != 0 && prepared_floor == floor).then(|| index.as_ptr())", """        let accepted = floor != 0 && prepared_floor == floor;
        if prepared_floor != 0 {
            let prior = slot.seen;
            let mark = if accepted { 1 } else { 2 };
            slot.seen |= mark;
            if prior != slot.seen {
                self.shared.histogram[if accepted { 3 } else { 4 }].fetch_add(1, Ordering::Relaxed);
                if prior != 0 {
                    self.shared.histogram[5].fetch_add(1, Ordering::Relaxed);
                }
            }
            if !accepted {
                self.shared.histogram[6].fetch_add(1, Ordering::Relaxed);
            }
        }
        accepted.then(|| index.as_ptr())""")
replace("        Some(answer)\n    })", """        eprintln!("page_counts {:?}", shared.histogram.each_ref().map(|v| v.load(Ordering::Relaxed)));
        Some(answer)
    })""")
path.write_text(data)
