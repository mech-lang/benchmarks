"""A development-only host relink, same ABI and generated objects for both arms."""
from pathlib import Path
import subprocess,sys,os,difflib
arm=sys.argv[1]
if arm not in ('base','stripe'):raise ValueError(arm)
dest=Path('trials/after-'+arm).resolve()
subprocess.run([sys.executable,'-B','changes/history/make.py',str(dest),'standard'],check=True)
if arm=='base':sys.exit()
rel='hosts/gpu/src/native_artifact/compact_runtime/sliding_history.rs'
runtime=dest/'gpu/src/native_artifact/compact_runtime/sliding_history.rs'
src=runtime.read_text()
def change(s,a,b):
    if s.count(a)!=1:raise ValueError(a)
    return s.replace(a,b)
s=change(src,'unsafe fn with_scope(','''// A legal history request can arrive earlier than it is worth starting
// producers. Keep short scans on the ordinary path until one complete
// stripe fits beyond the serial window, including the fill lookahead.
fn can_pipeline_history(len: usize) -> bool {
    len >= WINDOW + STRIPE_PAGES * CHUNK + INPUT_RESERVE
}

unsafe fn with_scope(''')
s=change(s,'if len < PARALLEL_HISTORY_MIN || len > isize::MAX as usize || bytes.is_null() {',
           'if !can_pipeline_history(len) || len > isize::MAX as usize || bytes.is_null() {')
runtime.write_text(s)
test=runtime.with_name('sliding_history_tests.rs')
original=test.read_text()
more='''
#[test]
fn a_single_stripe_after_the_serial_window_enables_the_pipeline() {
    for pages in 0..=2 * STRIPE_PAGES {
        let through = WINDOW + pages * CHUNK;
        let end = through + INPUT_RESERVE;
        assert_eq!(can_pipeline_history(through), pages > STRIPE_PAGES);
        assert_eq!(can_pipeline_history(end - 1), pages > STRIPE_PAGES);
        assert_eq!(can_pipeline_history(end), pages >= STRIPE_PAGES);
        assert_eq!(can_pipeline_history(end + 1), pages >= STRIPE_PAGES);
    }
    assert!(!can_pipeline_history(0));
    assert!(!can_pipeline_history(PARALLEL_HISTORY_MIN));
    assert!(can_pipeline_history(usize::MAX));
}
'''
test.write_text(original+more)
with (dest/'runtime.patch').open('w') as out:
    for path,a,b in ((rel,src,s),(rel.replace('.rs','_tests.rs'),original,original+more)):
        out.writelines(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+path,tofile='b/'+path))
