"""Prepare CPU-only entry points from the pinned CFAL release in a scratch directory."""
import argparse
import json
import re
import struct
import subprocess
from pathlib import Path

from baseline_cpu import REVISION
from run import ROOT, file_digest


def read(tree, rel):
    return subprocess.check_output(["git", "show", REVISION + ":" + rel], cwd=tree).decode()


def change(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"expected one occurrence of {old!r}")
    return text.replace(old, new)


def flash(text):
    text = change(text, "tor(1) / (tor(1) + tor(i))", "tor(1)")
    return text[:text.index('  fprintf(stderr, "L2 norm')] + r'''  bad = with {
    (0 * shape(O) <= iv < shape(O)): toi(O[iv] != tor(1));
  }: fold(+, 0);
  fprintf(stderr, "elapsed %.17g %s\n", time, unit);
  printf("errors %d\n", bad);
  return 0;
}
'''


def sparse_grid(rhs, ref):
    """Read the twenty nonzero cells, keeping the host memory cost bounded."""
    n = ref["n"]
    if rhs.stat().st_size != 8 * n**3 or file_digest(rhs) != ref["input_sha256"]:
        raise ValueError("different NAS input")
    points = []
    with rhs.open("rb") as f:
        offset = 0
        for buf in iter(lambda: f.read(1 << 20), b""):
            if buf.count(0) != len(buf):
                for j, (val,) in enumerate(struct.iter_unpack("<d", buf)):
                    if val:
                        z, rest = divmod(offset + j, n * n)
                        y, x = divmod(rest, n)
                        points.append((z, y, x, val))
            offset += len(buf) // 8
    if sorted(t[3] for t in points) != [-1.] * 10 + [1.] * 10:
        raise ValueError("unexpected grid")
    return points


def grid(text, points, n):
    # SaC's restriction starts at even indices. The NAS interior starts at
    # odd indices. Keep the original SaC initializer's one-cell periodic shift.
    init = ["v = genarray([N, N, N], 0d);"]
    for z, y, x, val in points:
        coord = [(j + 1) % n for j in (z, y, x)]
        init.append(f"v{coord} = {int(val)}d;")
    init.append("v = _hideValue_SxA_(0, v);")
    text = change(text, "use Input: all;", "")
    text = change(text, "v = init(N);", "\n  ".join(init))
    return text[:text.index('  fprintf(stderr, "Calculation took')] + r'''  fprintf(stderr, "elapsed %.17g %s\n", time, unit);
  printf("%.17g\n", r);
  return 0;
}
'''


def hull(text, *, original=False):
    # The release forgets the start offset for both recursive branches.
    if not original:
        text = change(text, "hull[lcount] = rk;", "hull[hull_count + lcount] = rk;")
    return text[:text.index('  printf("%lf')] + r'''  fprintf(stderr, "elapsed %.17g %s\n", time, unit);
  for (i = 0; i < shape(hull)[0]; i++) {
    printf("%.17g %.17g\n", hull[i, 0], hull[i, 1]);
  }
  return 0;
}
'''


def prepare(tree, inputs, directory):
    directory.mkdir(parents=True, exist_ok=True)
    def put(file, text):
        (directory / file).write_text(text)

    put("matched.sac", flash(read(tree, "FlashAttention/sac/src/flash.sac")))
    quickhull = read(tree, "quickhull/sac/src/quickhull.sac")
    put("hull-original.sac", hull(quickhull, original=True))
    put("hull.sac", hull(quickhull))
    source = read(tree, "MG/sac/src/MG.sac")
    for r in json.loads((ROOT / "results/apple-m1-full/grid-mech.json").read_text())["runs"]:
        name = r["dataset"]
        points = sparse_grid(inputs / name / "rhs.bin", r)
        put(f"grid-{name}.sac", grid(source, points, r["n"]))

    # The CPU-only graph driver has no GPU context to synchronize.
    dace = change(read(tree, "MG/dace/mg_dace.py"), "import cupy\n", "")
    dace, count = re.subn(r"(?m)^ +cupy\.cuda\.runtime\.deviceSynchronize\(\)\n", "", dace)
    if count != 2:
        raise ValueError("unexpected device barriers")
    put("mg_dace.py", dace)

    put("Flash_custom.hs", read(tree, "FlashAttention/accelerate/src/Flash_custom.hs"))
    original = read(tree, "MG/accelerate/src/MG.hs")
    put("MG-mirror.hs", original)
    # NAS uses periodic boundaries. Preserve the original as a control.
    put("MG.hs", change(original, "    mirror\n", "    wrap\n"))
    put("Main.hs", (ROOT / "m1/Other.hs").read_text())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("cfal", "inputs", "build"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    prepare(args.cfal, args.inputs, args.build)
