from pathlib import Path
import difflib,subprocess,sys
dest=Path("trials/after-demand").resolve()
subprocess.run([sys.executable,'-B','changes/history/make.py',str(dest),'standard'],check=True)
rt=dest/"gpu/src/native_artifact/compact_runtime"
path=rt/'sliding_history.rs'
start="""        if let Some(start) = self.start.take() {
            start();
        }
"""
guard="""        if page < 2 || page >= self.shared.end {
            return None;
        }
"""
newguard="""        // A probe in the initial window or trailing partial page cannot
        // use prepared history. Keep the deferred launch for a useful page.
        if page < WINDOW / CHUNK || page >= self.shared.end {
            return None;
        }
"""
tests=rt/'sliding_history_tests.rs'
old="""        assert!(window.with_page(&data[1..], 2, |_| ()).is_none());
        assert_eq!(budget.used_bytes(), 0);
"""
new=old+"""        for page in [0, WINDOW / CHUNK - 1, end, usize::MAX] {
            assert!(window.page(page).is_none());
            assert_eq!(budget.used_bytes(), 0);
        }
"""
later="""            let _first = window.page(2);
            assert_eq!(budget.used_bytes(), charge);
"""
subsequent="""            assert!(window.page(WINDOW / CHUNK - 1).is_none());
            assert!(window.page(end).is_none());
            assert_eq!(budget.used_bytes(), 0);
            let _first = window.page(WINDOW / CHUNK);
            assert_eq!(budget.used_bytes(), charge);
"""
with (dest/'runtime.patch').open('x' if not (dest/'runtime.patch').exists() else 'w') as f:
    for p,edits in ((path,[(start+guard,newguard+start)]),(tests,[(old,new),(later,subsequent)])):
        original=text=p.read_text()
        for before,after in edits:
            if text.count(before)!=1:raise ValueError(before)
            text=text.replace(before,after)
        p.write_text(text)
        rel='hosts/gpu/src/native_artifact/compact_runtime/'+p.name
        f.writelines(difflib.unified_diff(original.splitlines(True),text.splitlines(True),fromfile="a/"+rel,tofile="b/"+rel))
