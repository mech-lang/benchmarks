"""Load the pinned CPU graphs and time a NAS V-cycle sequence from zero."""
import sys
import time
from pathlib import Path

import dace
import numpy as np
from dace.sdfg.utils import load_precompiled_sdfg


def execute(folder, size, steps, rhs):
    sys.path.insert(0, str(folder))
    from mg_dace import mg3P_dace

    # All views below have the exact C-contiguous strides of their SDFG descriptors.
    dace.Config.set("compiler", "allow_view_arguments", value=True)
    (resid, rprj, psinv, interp, combo, norm) = [
        load_precompiled_sdfg(str(folder / ".dacecache" / f"mg_dace_{name}_dace"))
        for name in ("resid", "rprj3", "psinv", "interp", "combo", "norm2u3")
    ]
    lt = size.bit_length() - 1
    sides = [2**i + 2 for i in range(lt + 1)]
    offsets = [0] * (lt + 1)
    for level in range(lt - 1, 0, -1):
        offsets[level] = offsets[level + 1] + sides[level + 1]**3
    n = sides[lt]
    total = offsets[1] + sides[1]**3
    u = np.zeros(total, dtype=np.float64)
    r = np.empty_like(u)
    v = np.empty((n, n, n), dtype=np.float64)
    # Load the NAS interior and fill the periodic halo before starting the timer.
    with rhs.open("rb") as stream:
        for k in range(1, n - 1):
            v[k, 1:-1, 1:-1] = np.fromfile(stream, dtype="<f8", count=size*size).reshape(size, size)
        if stream.read(1):
            raise ValueError("unexpected input length")
    v[1:-1, 1:-1, 0] = v[1:-1, 1:-1, -2]
    v[1:-1, 1:-1, -1] = v[1:-1, 1:-1, 1]
    v[1:-1, 0, :] = v[1:-1, -2, :]
    v[1:-1, -1, :] = v[1:-1, 1, :]
    v[0, :, :] = v[-2, :, :]
    v[-1, :, :] = v[1, :, :]
    a = np.array([-8/3, 0., 1/6, 1/12])
    c = np.array([-3/8, 1/32, -1/64, 0.] if steps == 4 else [-3/17, 1/33, -1/61, 0.])
    uu, rr = [x[:n**3].reshape(n, n, n) for x in (u, r)]
    vf = v.ravel()

    # MG/dace/mg.py::_func, using the equivalent explicit-level helper in mg_dace.py.
    start = time.perf_counter()
    resid(u=uu, v=v, r=rr, a=a, n0i=n, n0j=n, n0k=n)
    norm(r=rr, dn=size**3, n0i=n, n0j=n, n0k=n)
    for _ in range(steps):
        mg3P_dace(lt, 1, sides, sides, sides, offsets, u, vf, r, a, c, n, n, n,
                  resid, rprj, psinv, interp, combo)
        resid(u=uu, v=v, r=rr, a=a, n0i=n, n0j=n, n0k=n)
    rms, _ = norm(r=rr, dn=size**3, n0i=n, n0j=n, n0k=n)
    elapsed = time.perf_counter() - start
    print("elapsed", elapsed, "s", file=sys.stderr)
    print(np.asarray(rms).item())


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    if len(sys.argv) == 2:
        import os
        sys.path.insert(0, str(folder))
        from mg_dace import get_mg_dace
        os.chdir(folder)
        dace.Config.set("compiler", "cpu", "executable", value=os.environ["CXX"])
        dace.Config.set("compiler", "cpu", "args", value=(
            "-std=c++17 -fPIC -O3 -mcpu=native -ffp-contract=off -fno-fast-math "
            "-Wno-unused-parameter -Wno-unused-label"))
        get_mg_dace("dace_cpu")
    else:
        execute(folder, int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4]))
