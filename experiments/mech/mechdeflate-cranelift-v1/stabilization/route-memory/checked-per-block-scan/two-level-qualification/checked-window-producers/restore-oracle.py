"""Compile the original page builder as an independent one-stripe oracle."""
from pathlib import Path
from hashlib import sha256
import tarfile,sys
p=Path(__file__).parent
with tarfile.open(sys.argv[1]) as archive:
    old=archive.extractfile('silesia-throughput/probe-encoder-token-packets/probe-host.rs').read()
assert sha256(old).hexdigest()=='a12e15131141fa58131f473384c129541d5b0e41082a221688c00de4e40cfe94'
src=old.decode()
prefix=src[:src.index("type Encode =")]
body=src[src.index("fn estimate("):src.index('#[no_mangle]\npub unsafe extern "C" fn probe_encode(')]
driver="""
pub fn check(data:&[u8], mut accept:impl FnMut(usize,&[u64])){
    let count=(data.len()-EXTENT)/CHUNK;
    let closed=AtomicBool::new(false);
    let frontier=AtomicU64::new(0);
    let kernels=Kernels {refill:super::window_refill,rebase:super::window_rebase,scan:super::window_scan};
    let slots:Vec<_>=(0..count).map(|_|AtomicPtr::new(ptr::null_mut())).collect();
    let stripes=(count-2).div_ceil(STRIPE_PAGES);
    let mut next=2;
    // One stripe per oracle invocation caps retained reference memory at
    // eight pages. Original positions, input and two warmup banks are intact.
    for worker in 0..stripes {
        let schedule=Schedule{slots:&slots,frontier:&frontier,closed:&closed,prepare_all:true,workers:stripes};
        let pages=produce(data,worker,schedule,kernels);
        assert_eq!(pages.skipped,0);
        for (index,page) in pages.published {
            assert_eq!(index,next);
            accept(index,&page);
            next+=1;
        }
    }
    assert_eq!(count,next);
}
"""
(p/'oracle.rs').write_text('#![allow(dead_code)]\n'+prefix+body+driver)
