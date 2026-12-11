
from pathlib import Path
import subprocess
import sys

root = Path(__file__).parent
out = root / "native-source-phase"
p = Path(sys.argv[1])
p.mkdir()
code = (out/"check.rs").read_text()
code = """#[path = "../prepared-match-packets.rs"]
mod prepared_match_packets;
use std::mem::MaybeUninit;
use prepared_match_packets::{PageView, Scan, State};
""" + code
code = code.replace("    let mut compared = 0;", """    let mut compared = 0;
    let mut packets = vec![0; prepared_match_packets::WORDS];
    let mut destination = vec![MaybeUninit::new(0u64); PAGE/3 + 1];
    let mut combined = 0;
    let mut taken = 0;
    let mut declined = 0;
    let mut checks = 0;""")
begin = """
        compared += complete;
        drop(heap);"""
end = """
        compared += complete;
        let pages = prepared_match_packets::prepare(
            &mut packets, &data[begin..through], tokens, floor + 1
        ).unwrap();
        let scan = Scan {
            begin: begin - PAGE,
            stop: through - FULL_WINDOW_MARGIN + 1,
            indexed_through: through,
            floor: floor + 1,
        };
        let view = PageView::at(&packets, begin, &scan).unwrap();
        let mut counts = [0u32;320];
        let state = State { position: begin, tokens: 2, observations: 17 };
        destination[0].write(0x12345678);
        destination[1].write(0xabcdef);
        let result = view.consume(&scan, state, &mut destination, &mut counts);
        if let Some(result) = result {
            let n = result.tokens - state.tokens;
            assert!(n >= 4 && n <= complete);
            let introduced = &destination[2..result.tokens];
            let relative = (begin - scan.begin) as u64;
            for (actual, &want) in introduced.iter().zip(&tokens[..n]) {
                // Every introduced element is initialized by the group writer.
                assert_eq!(unsafe { actual.assume_init() }, want + (relative << 25));
            }
            verify_tally(data, begin, result.position, &tokens[..n], &counts,
                         result.observations - state.observations, &prior.lengths);
            assert!(pages > 0);
            assert_eq!(unsafe { destination[0].assume_init() }, 0x12345678);
            assert_eq!(unsafe { destination[1].assume_init() }, 0xabcdef);
            taken += n;
            combined += pages;
        } else {
            assert_eq!(pages, 0);
            declined += 1;
        }

        if page % 17 == 2 {
            // Narrow the actual caller capacities and phase boundaries. The
            // packet must decline before writing any token or frequency.
            let short = Scan { stop: begin + 1, ..scan };
            let mut unchanged = [MaybeUninit::new(23); 3];
            let mut profile = [7u32; 320];
            assert!(view.consume(&short, state, &mut unchanged, &mut profile).is_none());
            assert!(view.consume(&scan, state, &mut unchanged, &mut profile).is_none());
            assert_eq!(profile, [7;320]);
            assert!(unchanged.into_iter().all(|v| unsafe { v.assume_init() } == 23));
            let wrong = Scan { floor: scan.floor + 1, ..scan };
            assert!(PageView::at(&packets, begin, &wrong).is_none());
            let stale = Scan { indexed_through: scan.indexed_through + PAGE, ..scan };
            assert!(PageView::at(&packets, begin, &stale).is_none());
            checks += 4;
        }
        drop(heap);"""
assert code.count(begin) == 1
code = code.replace(begin, end)
code = code.replace("    (total_pages - 2, compared, selected_elapsed, prior_elapsed)",
    """    eprintln!("applied {combined} groups and {taken} tokens; {declined} ordinary pages; {checks} boundary checks");
    (total_pages - 2, compared, selected_elapsed, prior_elapsed)""")
(p/"check.rs").write_text(code)
deps = root / "runtime-carry" / "target" / "release" / "deps"
def lib(name):
    [p] = deps.glob(f"lib{name}-*.rlib")
    return p
args = ["rustc","+nightly-2026-03-03","--edition=2024","-Awarnings","-O",
    "-L",f"dependency={deps}","--extern",f"mech_core={lib('mech_core')}",
    "--extern",f"mech_gpu={lib('mech_gpu')}","-l","iconv","-l","resolv",
    "-C",f"link-arg={out}/diagnostic.o","-C","link-arg=../compiled-fill-transfer/kernels.o",
    "check.rs","-o","check"]
with (p/"build.log").open("wb") as f:
    r = subprocess.run(args,cwd=p,stdout=f,stderr=subprocess.STDOUT)
if r.returncode:
    print((p/"build.log").read_text()[-3200:])
    sys.exit(r.returncode)
