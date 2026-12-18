from pathlib import Path
import difflib,subprocess,sys
arm='trace'
dest=Path('trials/after-trace').resolve()
subprocess.run([sys.executable,'-B','changes/history/make.py',str(dest),'standard'],check=True)
p=dest/'gpu/src/native_artifact/compact_runtime/sliding_history.rs'
s=p.read_text()
match='        if let Some(start) = self.start.take() {'
if s.count(match)!=1:raise ValueError()
t=s.replace(match,match+'\n            eprintln!("first {} {}", page, self.shared.end);')
p.write_text(t)
(dest/'runtime.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),t.splitlines(True))))
