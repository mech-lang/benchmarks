"""Compare the paired Rust validator with widened endpoint arithmetic."""
from pathlib import Path
import subprocess
import sys
import tempfile

source = Path(sys.argv[1]).read_text()
loan = source[source.index("#[repr(C)]\n#[derive(Clone, Copy)]\npub struct Loan"):source.index("}", source.index("pub struct Loan {")) + 1]
ranges = source[source.index("#[derive(Clone, Copy)]\nstruct Range"):source.index("    /// # Safety", source.index("impl Loan {"))] + "}\n"
validator = source[source.index("#[inline(always)]\nfn valid_arguments"):source.index("// SAFETY: context and result are live.")]
harness = r"""
// Use the sizes and alignments of the two objects in the measured arm64 build.
#[repr(C, align(8))]
struct Context([u8; 216]);
#[repr(C, align(16))]
struct ResultStorage([u8; 128]);
fn expected(c: usize, r: usize, a: Loan, b: Loan) -> bool {
    let top = usize::MAX as u128;
    let interval = |p: usize, n: usize| (p as u128, p as u128 + n as u128);
    let clear = |(l,h), (x,y)| h <= x || y <= l || h == l || x == y;
    let ctx = interval(c, size_of::<Context>());
    let slot = interval(r, size_of::<ResultStorage>());
    let valid = |loan: Loan| {
        let bytes = interval(loan.data as usize, loan.capacity);
        loan.len <= loan.capacity && loan.capacity <= isize::MAX as usize &&
        (loan.capacity == 0 || !loan.data.is_null()) && bytes.1 <= top &&
        clear(bytes, ctx) && clear(bytes, slot)
    };
    c != 0 && c % align_of::<Context>() == 0 && ctx.1 <= top &&
    r != 0 && r % align_of::<ResultStorage>() == 0 && slot.1 <= top &&
    clear(ctx, slot) && valid(a) && valid(b)
}
fn main() {
    let top = usize::MAX;
    let half = isize::MAX as usize;
    let make = |p, len, capacity| Loan { data: std::ptr::without_provenance(p), len, capacity };
    let mut total = 0;
    let mut passed = 0;
    let mut check = |c: usize, r: usize, a: Loan, b: Loan| {
        let ok = valid_arguments(std::ptr::without_provenance(c), a, b, std::ptr::without_provenance_mut(r));
        assert_eq!(ok, expected(c, r, a, b));
        total += 1;
        passed += ok as usize;
    };
    for c in [0, 1, 8, 4096, half-215, half+1, half+9, top-223, top-215] {
        for r in [0, 1, 16, 4096, 8192, half-127, half+1, half+17, top-143, top-127,
                  c.wrapping_sub(128), c.wrapping_sub(112), c.wrapping_add(208), c.wrapping_add(216)] {
            for base in [c, r, half+1, 0] {
                for j in 0..=512 {
                    let p = base.wrapping_add(j).wrapping_sub(256);
                    for size in [0, 1, 8, 127, 128, 216, j, half, half+1, top-p, top] {
                        for n in [0, size, size.wrapping_add(1)] {
                            let a = make(p,n,size);
                            for b in [make(0,0,0), make(512,1,512),a] {
                                check(c,r,a,b);
                                check(c,r,b,a);
                            }
                        }
                    }
                }
            }
        }
    }
    assert!(passed > 0 && passed < total);
    println!("{total} paired checks against u128 endpoints, {passed} accepted.");
}
"""
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "joint.rs"
    path.write_text(loan + "\n" + ranges + validator + harness)
    binary = Path(folder) / "joint"
    subprocess.run(["rustc", "+nightly-2026-03-03", "--edition=2024", "-O", "-C",
                    "overflow-checks=on", str(path), "-o", str(binary)], check=True)
    subprocess.run([binary], check=True)
