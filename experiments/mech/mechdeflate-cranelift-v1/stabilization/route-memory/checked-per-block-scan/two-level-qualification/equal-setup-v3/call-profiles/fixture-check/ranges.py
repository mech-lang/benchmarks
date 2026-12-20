"""Check the generated Rust boundary code directly against widened intervals."""
from pathlib import Path
import subprocess
import sys
import tempfile

source = Path(sys.argv[1]).read_text()
declarations = source[source.index("pub struct Loan {"):source.index("}", source.index("pub struct Loan {")) + 1]
ranges = source[source.index("#[derive(Clone, Copy)]\nstruct Range"):source.index("    /// # Safety", source.index("impl Loan {"))] + "}\n"
harness = r"""
fn examine<const S: usize>() -> usize {
    let max = usize::MAX;
    let half = isize::MAX as usize;
    let mut checks = 0;
    for root in [0, half, max-S] {
        for offset in 0..=2*S {
            let base = root.wrapping_add(offset).wrapping_sub(S);
            let object = Range::object(std::ptr::without_provenance::<[u8; S]>(base));
            let end = base as u128 + S as u128;
            assert_eq!(object.is_some(), base != 0 && end <= max as u128);
            let Some(object) = object else {continue};
            for i in 0..=2*S {
                let start = base.wrapping_add(i).wrapping_sub(S);
                for cap in [0,1,2,S-1,S,S+1,i,half-1,half,half+1,max-start,max] {
                    let limit = start as u128 + cap as u128;
                    for n in [0,cap,cap.wrapping_add(1)] {
                        let loan = Loan { data: std::ptr::without_provenance(start), len: n, capacity: cap };
                        let range = loan.range();
                        let valid = n <= cap && cap <= half && limit <= max as u128
                            && (start != 0 || cap == 0);
                        assert_eq!(range.is_some(), valid);
                        if let Some(range) = range {
                            let overlap = cap != 0 && (start as u128) < end && (base as u128) < limit;
                            assert_eq!(range.overlaps_object(object), overlap);
                        }
                        checks += 1;
                    }
                }
            }
        }
    }
    checks
}
fn main() {
    for n in 0..1024 {
        let p = std::ptr::without_provenance::<u64>(n);
        assert_eq!(Range::object(p).is_some(), n != 0 && n % align_of::<u64>() == 0);
    }
    let count = examine::<1>() + examine::<3>() + examine::<16>()
        + examine::<128>() + examine::<216>();
    println!("{count} range comparisons against u128 endpoints, 1024 aligned and misaligned addresses.");
}
"""
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "ranges.rs"
    path.write_text(declarations + "\n" + ranges + harness)
    binary = Path(folder) / "check"
    subprocess.run(["rustc", "+nightly-2026-03-03", "--edition=2024", "-O", "-C",
                    "overflow-checks=on", str(path), "-o", str(binary)], check=True)
    subprocess.run([binary], check=True)
