"""Prepare one independently linked diagnostic host. Only the Cargo source paths change."""
import os,sys,shutil,subprocess,re,difflib
from pathlib import Path
root=Path(os.environ['MB'])
prior=Path(os.environ['JOB'])
dest=Path(sys.argv[1]).resolve()
mode=sys.argv[2]
def exact(s,before,after):
    if s.count(before)!=1: raise ValueError(before)
    return s.replace(before,after)

dest.mkdir()
gpu=dest/'gpu'
host=dest/'host'
shutil.copytree(root/'hosts/gpu/src',gpu/'src')
def expand(m):
    return 'path = "'+str((root/'hosts/gpu'/m.group(1)).resolve())+'"'
manifest=re.sub(r'path = "([^"]+)"',expand,(root/'hosts/gpu/Cargo.toml').read_text())
(gpu/'Cargo.toml').write_text(manifest)
for item in ('tests','examples','benches'):
    target=root/'hosts/gpu'/item
    if target.exists():(gpu/item).symlink_to(target)
for file in ('build.rs','build'):
    origin=root/'hosts/gpu'/file
    if origin.is_file():shutil.copyfile(origin,gpu/file)
    if origin.is_dir():shutil.copytree(origin,gpu/file)
prev=Path(os.environ['NEXT'])/'trials/plain3/combined/build'
shutil.copytree(prev/'src',host/'src')
shutil.copyfile(prev/'Cargo.lock',host/'Cargo.lock')
manifest=(prev/'Cargo.toml').read_text()
manifest=re.sub(r'path = "(?:\.\./)+Users/','path = "/Users/',manifest)
manifest=manifest.replace(str(prior/'trial-price'),str(root))
manifest=manifest.replace(str(root/'hosts/gpu'),str(gpu))
(host/'Cargo.toml').write_text(manifest)
if mode not in ('defer','lazy','thin','standard','eager'):raise ValueError(mode)
deltas=[]
for name in ('compact_runtime/mod.rs','compact_runtime/sliding_history.rs','program/compact/prepared_matches.rs'):
    rel=Path('hosts/gpu/src/native_artifact')/name
    source=(root/rel).read_text()
    code=source if mode=='standard' else (prior/('trial-startup' if mode=='eager' else 'trial-demand')/rel).read_text()
    if mode in ('lazy','thin') and name=='compact_runtime/sliding_history.rs':
        code=exact(code,'''    let mut storage = Storage::new(budget, page_storage + WORKERS * scratch_words)?;
    let (pages, scratch) = storage.words.split_at_mut(page_storage);
    let mut pages = pages.chunks_exact_mut(page_words);''','''    // Some paths never request history. Keep the budget untouched until the
    // first read. Storage outlives every slot and all scoped workers.
    let mut storage = None;''')
        code=exact(code,'words: pages.next().unwrap(),','words: &mut [],')
        code=exact(code,'''        let mut stripes = scratch.chunks_exact_mut(scratch_words).enumerate();
        let mut start = || {
            for (worker, words) in stripes.by_ref() {''','''        let mut pending = Some(&mut storage);
        let mut start = || {
            let Some(storage) = pending.take() else { return };
            let Some(backing) = Storage::new(budget, page_storage + WORKERS * scratch_words) else {
                return;
            };
            let (pages, scratch) = storage.insert(backing).words.split_at_mut(page_storage);
            // No producer exists yet. An unpublished slot is never readable.
            for (slot, words) in shared.slots.iter().zip(pages.chunks_exact_mut(page_words)) {
                let Ok(mut slot) = slot.try_lock() else { return };
                slot.words = words;
            }
            for (worker, words) in scratch.chunks_exact_mut(scratch_words).enumerate() {''')
        code=exact(code,'/// Decline before consuming on reservation failure. On a partial','/// An unavailable reservation leaves all slots unpublished. On a partial')
        if mode=='thin':
            code=exact(code,'let page_storage = LEAD_PAGES * page_words;', '''// Pages are addressed modulo the lead distance, with page < end.
    let page_storage = LEAD_PAGES.min(end) * page_words;''')
    deltas.extend(difflib.unified_diff(source.splitlines(True),code.splitlines(True),fromfile='a/'+str(rel),tofile='b/'+str(rel)))
    (dest/'gpu/src/native_artifact'/name).write_text(code)
(dest/'runtime.patch').write_text(''.join(deltas))
