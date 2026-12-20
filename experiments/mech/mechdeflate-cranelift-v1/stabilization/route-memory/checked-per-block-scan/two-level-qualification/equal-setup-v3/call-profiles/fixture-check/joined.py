"""Extend the joint boundary grid with both sides of the quarter-space limit."""
import ast
from pathlib import Path
import subprocess
import sys
import tempfile

original = Path(__file__).with_name("joint.py")
tree = ast.parse(original.read_text())
text, = [ast.literal_eval(stmt.value) for stmt in tree.body
         if isinstance(stmt, ast.Assign) and stmt.targets[0].id == "harness"]
assert text.count("for c in [0, 1, 8, 4096,") == 1
text = text.replace("for c in [0, 1, 8, 4096,",
                    "let q = top/4; for c in [q-223, q-215, q-7, q+1, q+9, 0, 1, 8, 4096,")
text = text.replace("for r in [0, 1, 16, 4096,", "for r in [q-143, q-127, q-15, q+1, q+17, 0, 1, 16, 4096,")
text = text.replace("[c, r, half+1, 0]", "[c, r, q+1, half+1, 0]")
text = text.replace("216, j, half,", "216, j, q-1, q, q+1, half,")
text = text.replace("make(512,1,512),a]", "make(512,1,512), make(q,1,q), make(q+1,1,q), a]")

source = Path(sys.argv[1]).read_text()
loan = source[source.index("#[repr(C)]\n#[derive(Clone, Copy)]\npub struct Loan"):source.index("}", source.index("pub struct Loan {")) + 1]
ranges = source[source.index("#[derive(Clone, Copy)]\nstruct Range"):source.index("    /// # Safety", source.index("impl Loan {"))] + "}\n"
validator = source[source.index("#[inline(always)]\nfn valid_arguments"):source.index("// SAFETY: context and result are live.")]
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "joined.rs"
    path.write_text(loan + "\n" + ranges + validator + text)
    binary = Path(folder) / "joined"
    subprocess.run(["rustc", "+nightly-2026-03-03", "--edition=2024", "-O", "-C",
                    "overflow-checks=on", str(path), "-o", str(binary)], check=True)
    subprocess.run([binary], check=True)
