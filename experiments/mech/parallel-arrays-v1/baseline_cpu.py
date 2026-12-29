"""Run the pinned CFAL CPU baselines locally. Each implementation runs alone."""

import argparse
import json
import math
import os
import platform
import shutil
import struct
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean, stdev

import array_cpu
from nbody_report import STUDY
from run import ROOT, digest, file_digest

REVISION = "a49156d464b06840331629d88385d4777203b6e0"
PARLAY = "36459f42a84207330eae706c47e6fab712e6a149"
SUPPORT = ROOT / "m1/baselines"
FLAGS = ["-Ofast", "-mcpu=apple-m1", "-fopenmp"]
STRICT = ["-O3", "-mcpu=apple-m1", "-fopenmp", "-fno-math-errno", "-ffp-contract=off"]


def output(cmd, **kwargs):
    return subprocess.check_output(cmd, text=True, **kwargs).strip()


def prepare():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cfal", required=True, type=Path)
    p.add_argument("--mech", required=True, type=Path)
    p.add_argument("--work", required=True, type=Path)
    p.add_argument("--kernel", choices=["all", *RUNNERS], default="all")
    p.add_argument("--samples", type=int, default=2)
    args = p.parse_args()
    if args.samples < 2:
        p.error("need at least two samples")
    args.work = args.work.resolve()
    args.work.mkdir(parents=True, exist_ok=True)
    args.cfal = args.cfal.resolve()
    args.mech = args.mech.resolve()
    if output(["git", "rev-parse", "HEAD"], cwd=args.cfal) != REVISION:
        raise ValueError("wrong CFAL revision")
    subprocess.run(
        [
            "git",
            "diff",
            "--exit-code",
            "HEAD",
            "--",
            "nbody-naive/baseline-cpu",
            "MG/baseline-cpu",
            "quickhull/baseline",
            "FlashAttention/baseline-cpu",
        ],
        cwd=args.cfal,
        check=True,
    )
    args.sdk = output(["xcrun", "--show-sdk-path"])
    args.cc = ["gcc-16", "-isysroot", args.sdk]
    args.driver = args.mech / "target/release/examples/fused_qualification"
    return args


def metadata(args, workers):
    return dict(
        kernel=args.kernel,
        cpu=output(["sysctl", "-n", "machdep.cpu.brand_string"]),
        system=platform.platform(),
        started_utc=datetime.now(timezone.utc).isoformat(),
        power=output(["pmset", "-g", "batt"]).splitlines()[0],
        workers=workers,
        cfal=REVISION,
        gcc=output(["gcc-16", "--version"]).splitlines()[0],
        mech_revision=output(["git", "rev-parse", "HEAD"], cwd=args.mech),
        runs=[],
    )


def save(args, data):
    path = args.work / (args.kernel + ".json")
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def write_variant(src, dst, changes):
    text = src.read_text()
    for marker, replacement in changes:
        if text.count(marker) != 1:
            raise ValueError(f"unexpected source at {marker}")
        text = text.replace(marker, replacement)
    dst.write_text(text)


def run_c(args, exe, params, workers, folder):
    env = dict(
        os.environ,
        OMP_NUM_THREADS=str(workers),
        OMP_DYNAMIC="FALSE",
        PARLAY_NUM_THREADS=str(workers),
    )
    run = subprocess.run(
        [exe, *map(str, params)],
        cwd=folder,
        env=env,
        text=True,
        capture_output=True,
        timeout=1800,
        check=False,
    )
    if run.returncode:
        raise ValueError(f"{exe.name}: {run.returncode}: {run.stderr[-1200:]}")
    return run.stdout, run.stderr


def checked_time(seconds):
    if not (math.isfinite(seconds) and seconds > 0):
        raise ValueError("invalid elapsed time")
    return seconds


def rse(values):
    """Relative standard error of the arithmetic mean of positive timings."""
    if len(values) < 2:
        return None
    return stdev(values) / math.sqrt(len(values)) / fmean(values)


def nbody(args):
    # Keep the authors' entire force and integration loops. Export every final
    # coordinate after the timer. Restart the process to reset the initial state.
    src = args.cfal / "nbody-naive/baseline-cpu/nbody.c"
    tmp = args.work / "nbody"
    tmp.mkdir(exist_ok=True)
    write_variant(
        src,
        tmp / "main.c",
        [
            (
                "  free_points(positions);",
                """
  FILE *out = fopen("positions.bin", "wb");
  if (!out) return 2;
  for (int j=0; j<n; ++j) {
    double xyz[] = {positions.x[j], positions.y[j], positions.z[j]};
    if (fwrite(xyz, sizeof(double), 3, out) != 3) return 3;
  }
  if (fclose(out)) return 4;
  free_points(positions);""",
            )
        ],
    )
    data = metadata(args, 4)
    data.update(
        source_sha256=file_digest(src),
        driver_sha256=file_digest(args.driver),
        mech_source_sha256=file_digest(ROOT / "nbody-openmp.mec"),
        builds={},
    )
    for name, flags in [("optimized", FLAGS), ("strict", STRICT)]:
        subprocess.run([*args.cc, *flags, "main.c", "-lm", "-o", name], cwd=tmp, check=True)
        data["builds"][name] = dict(flags=flags, executable_sha256=file_digest(tmp / name))

    for n, steps in STUDY.items():
        nbody_case(args, tmp, data, n, steps)


def nbody_case(args, tmp, data, n, steps):
    case = dict(
        P=dict(shape=[n, 3], values=[float(i * j) for i in range(n) for j in (1, 2, 3)]),
        M=dict(shape=[n, 1], values=[1.0] * n),
        delta=0.01,
        count={"u64": n},
        iterations={"u64": steps},
    )
    row = dict(
        n=n,
        steps=steps,
        input_sha256=digest(json.dumps(case, sort_keys=True).encode()),
        mech=[],
        optimized=[],
        strict=[],
    )
    data["runs"].append(row)

    def call(kind):
        if kind == "mech":
            meta, times, buf = array_cpu.execute(args.driver, tmp, "nbody-openmp", case, 0, 4)
            if meta["layout"]["schedule"] != "stream-reduce":
                raise ValueError("wrong schedule")
            if row.get("objects", meta["objects"]) != meta["objects"]:
                raise ValueError("different native code")
            row["objects"] = meta["objects"]
            (seconds,) = times
        else:
            out, _ = run_c(args, tmp / kind, [n, steps, 1], 4, tmp)
            seconds = float(out)
            buf = (tmp / "positions.bin").read_bytes()
        if len(buf) != 24 * n or not all(
            math.isfinite(x) for (x,) in struct.iter_unpack("<d", buf)
        ):
            raise ValueError("wrong output size or nonfinite position")
        sha = digest(buf)
        if row.get(kind + "_sha256", sha) != sha:
            raise ValueError("inconsistent cold runs")
        row[kind + "_sha256"] = sha
        row[kind].append(checked_time(seconds))
        (tmp / f"{kind}-{n}.bin").write_bytes(buf)
        print(n, kind, seconds, sha[:10], flush=True)
        save(args, data)

    def compare(kind):
        def coords(name):
            return struct.unpack(f"<{3 * n}d", (tmp / f"{name}-{n}.bin").read_bytes())

        x, y = coords(kind), coords("mech")
        row[kind + "_max_abs_error"] = max(abs(a - b) for a, b in zip(x, y))
        row[kind + "_matched"] = all(
            math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(x, y)
        )
        print(n, kind, "matched", row[kind + "_matched"], row[kind + "_max_abs_error"], flush=True)
        return row[kind + "_matched"]

    for i in range(args.samples):
        for kind in ("optimized", "mech") if i % 2 == 0 else ("mech", "optimized"):
            call(kind)
    compare("optimized")
    for _ in range(args.samples):
        call("strict")
    compare("strict")
    save(args, data)


def check_port(exe, tmp):
    """Two blocks exercise online normalization and non-identical NEON lanes."""
    n = 256
    results = []
    for d in (64, 128):

        def pattern(a, b):
            return [[((a * i + b * j + i * j) % 31 - 15) / 64 for j in range(d)] for i in range(n)]

        q, k, v = pattern(3, 7), pattern(11, 17), pattern(5, 19)
        payload = f"{d} {n}\n" + "".join(
            " ".join(map(str, row)) + "\n" for m in (q, k, v) for row in m
        )
        subprocess.run(
            [exe, "128", "-io"],
            cwd=tmp,
            env=dict(os.environ, OMP_NUM_THREADS="1"),
            input=payload,
            text=True,
            check=True,
            capture_output=True,
            timeout=30,
        )
        buf = (tmp / "output-0.bin").read_bytes()
        got = struct.unpack(f"<{n * d}f", buf)
        # All inputs are binary fractions. Use FP64 and a direct softmax.
        cols = list(zip(*v))
        expected = []
        for query in q:
            dots = [math.sumprod(query, key) for key in k]
            peak = max(dots)
            w = [math.exp(s - peak) for s in dots]
            total = math.fsum(w)
            expected.extend(math.sumprod(w, col) / total for col in cols)
        error = max(abs(x - y) for x, y in zip(got, expected, strict=True))
        if not all(map(math.isfinite, got)) or error > 2e-6:
            raise ValueError(f"nonuniform NEON control failed for d={d}: {error}")
        results.append(
            dict(
                n=n,
                d=d,
                input_sha256=digest(payload.encode()),
                output_sha256=digest(buf),
                max_abs_error=error,
            )
        )
    return results


def build_attention(args):
    """Build the same tiled C control for the serial and OpenMP comparisons."""
    src = args.cfal / "FlashAttention/baseline-cpu"
    tmp = args.work / "attention"
    shutil.copytree(src, tmp, dirs_exist_ok=True)
    mul = Path("matmul/src/matmul.c")
    main = "flash_attention_cpu.c"
    write_variant(src / mul, tmp / mul, [("#include <immintrin.h>", '#include "neon.h"')])
    write_variant(
        src / main,
        tmp / main,
        [
            ("#include <cblas.h>", ""),  # unused, BLAS calls commented out upstream
            ("r < 10;", f"r < {args.samples};"),
            (
                "gettimeofday(&tv2, NULL);",
                """gettimeofday(&tv2, NULL);
        char path[64];
        snprintf(path, sizeof(path), "output-%d.bin", r);
        FILE *fp = fopen(path,"wb");
        if (!fp || fwrite(O, sizeof(float), N*d, fp) != N*d || fclose(fp)) return 2;""",
            ),
        ],
    )
    cc = [*args.cc, *FLAGS[:-1], "-I", SUPPORT, "-I", "matmul/include"]
    subprocess.run([*cc, "-c", mul, "-o", "matmul.o"], cwd=tmp, check=True)
    exe = tmp / "flash"
    subprocess.run([*cc, "-fopenmp", main, "matmul.o", "-lm", "-o", exe], cwd=tmp, check=True)
    return exe, dict(
        flags=FLAGS,
        block=128,
        mixed_controls=check_port(exe, tmp),
        main_sha256=file_digest(src / main),
        matmul_sha256=file_digest(src / mul),
        neon_sha256=file_digest(SUPPORT / "neon.h"),
        executable_sha256=file_digest(exe),
    )


def attention(args):
    import packed
    from portability import datasets

    exe, control = build_attention(args)
    tmp = exe.parent
    data = metadata(args, 1)
    data.update(**control, driver_sha256=file_digest(args.driver),
                mech_source_sha256=file_digest(packed.SOURCE))
    for ds in datasets(True):
        if ds["workload"] != "attention":
            continue
        n, d = map(int, ds["dataset"].split("-"))
        out, _ = run_c(args, exe, [d, n, 128], 1, tmp)
        times = [checked_time(float(x)) for x in out.splitlines()]
        print(n, d, "NEON", times, flush=True)
        ones = struct.pack("<f", 1.0) * (n * d)
        row, buf = packed.execute(args.driver, tmp, n, d, ones * 3, args.samples)
        if len(times) != args.samples or buf != ones:
            raise ValueError("invalid timing or non-unit output")
        baseline = (tmp / "output-0.bin").read_bytes()
        if len(baseline) != len(buf) or any(
            (tmp / f"output-{i}.bin").read_bytes() != baseline for i in range(1, args.samples)
        ):
            raise ValueError("unstable attention output")
        values = {x for (x,) in struct.iter_unpack("<f", baseline)}
        if not all(map(math.isfinite, values)):
            raise ValueError("non-finite attention result")
        error = max(abs(x - 1.0) for x in values)
        print(n, d, "Mech", row["samples_seconds"], "max error", error, flush=True)
        data["runs"].append(
            dict(
                n=n,
                d=d,
                mech=row["samples_seconds"],
                optimized=times,
                optimized_matched=error <= 2e-6,
                objects=row["objects"],
                optimized_range=[min(values), max(values)],
                optimized_max_abs_error=error,
                optimized_sha256=digest(baseline),
                input_sha256=row["input_sha256"],
                output_sha256=digest(buf),
            )
        )
        save(args, data)


def quickhull(args):
    from qualify import POINTS, generate_points, point_generator

    base = args.cfal / "quickhull/baseline"
    parlay = base / "parlaylib"
    if output(["git", "rev-parse", "HEAD"], cwd=parlay) != PARLAY or output(
        ["git", "status", "--porcelain"], cwd=parlay
    ):
        raise ValueError("wrong Parlay revision")
    tmp = args.work / "quickhull"
    tmp.mkdir(exist_ok=True)
    write_variant(
        base / "hull.cpp",
        tmp / "hull.cpp",
        [
            (
                "    timer.stop();",
                """    timer.stop();
    std::ofstream file("vertices-"+std::to_string(i)+".bin", std::ios::binary);
    file.write(reinterpret_cast<const char*>(hull_is.data()), sizeof(indexT)*hull_is.size());
    file.close();
    if (!file) return 2;""",
            )
        ],
    )
    # Keep (b-a) cross (b-a) zero even for large integer coordinates on arm64.
    flags = ["-std=c++17", "-O3", "-pthread", "-Wall", "-ffp-contract=off"]
    exe = tmp / "hull"
    subprocess.run(["clang++", *flags, "-I", base, tmp / "hull.cpp", "-o", exe], check=True)
    gen = point_generator(args.cfal, tmp)
    data = metadata(args, 1)
    data.update(
        flags=flags,
        clang=output(["clang++", "--version"]).splitlines()[0],
        parlay=PARLAY,
        source_sha256=file_digest(base / "hull.cpp"),
        executable_sha256=file_digest(exe),
        rng_sha256=file_digest(ROOT / "points_rng.c"),
    )
    for name in ("circle", "rectangle", "quadratic"):
        n = 100_000_000
        folder = tmp / name
        folder.mkdir(exist_ok=True)
        path = folder / "points.bin"
        generate_points(gen, name, n, path)
        print(name, "MD5 verified", POINTS[name], flush=True)
        out, _ = run_c(args, exe, [path, args.samples], 1, folder)
        times = [checked_time(float(x)) for x in out.splitlines()]
        outputs = [(folder / f"vertices-{i}.bin").read_bytes() for i in range(args.samples)]
        buf = outputs[0]
        if (
            len(times) != args.samples
            or not buf
            or len(set(outputs)) != 1
            or any(i >= n for (i,) in struct.iter_unpack("<I", buf))
        ):
            raise ValueError("unstable or invalid hull")
        print(name, "PBBS", times, "vertices", len(buf) // 4, flush=True)
        data["runs"].append(
            dict(
                n=n,
                dataset=name,
                input_md5=POINTS[name],
                input_sha256=file_digest(path),
                optimized=times,
                optimized_count=len(buf) // 4,
                optimized_sha256=digest(buf),
            )
        )
        save(args, data)


def multigrid(args):
    src = args.cfal / "MG/baseline-cpu"
    tmp = args.work / "multigrid"
    build = tmp / "fortran"
    shutil.copytree(src, build, dirs_exist_ok=True)
    mg = Path("MG/mg.f90")
    # Dump the actual finest-grid RHS after initialization. Skip the halo.
    write_variant(
        src / mg,
        build / mg,
        [
            (
                "integer n1, n2, n3, nit",
                """integer n1, n2, n3, nit, jj, kk
      logical written""",
            ),
            (
                "call timer_stop(T_init)",
                """call timer_stop(T_init)
      inquire(file='rhs.bin',exist=written)
      if (.not.written) then
         open(77,file='rhs.bin',form='unformatted',access='stream',status='new')
         do kk=1,n3-2
            do jj=1,n2-2
               write(77) v(2+n1*(jj+n2*kk):n1-1+n1*(jj+n2*kk))
            enddo
         enddo
         close(77)
      endif""",
            ),
            (
                "t = timer_read(T_bench)",
                """t = timer_read(T_bench)
      write(*,*) 'CFAL_TIME ', t, rnm2""",
            ),
        ],
    )
    data = metadata(args, 1)
    data.update(
        source_sha256=file_digest(src / mg),
        flags=["-O3", "-fopenmp"],
        fortran=output(["gfortran-16", "--version"]).splitlines()[0],
    )
    for name, n, steps in [("A", 256, 4), ("B", 256, 20), ("C", 512, 20)]:
        folder = tmp / name
        folder.mkdir(exist_ok=True)
        rhs = folder / "rhs.bin"
        rhs.unlink(missing_ok=True)
        subprocess.run(
            [
                "make",
                "mg",
                f"CLASS={name}",
                "CC=" + " ".join(args.cc),
                "UCC=cc",
                f"FC=gfortran-16 -isysroot {args.sdk}",
            ],
            cwd=build,
            check=True,
            stdout=subprocess.DEVNULL,
        )
        exe = build / f"bin/mg.{name}.x"
        times = []
        values = []
        for i in range(args.samples):
            out, err = run_c(args, exe, [], 1, folder)
            (folder / f"log-{i}.txt").write_text(out + err)
            if "VERIFICATION SUCCESSFUL" not in out or rhs.stat().st_size != 8 * n**3:
                raise ValueError(f"NAS verification failed for class {name}")
            (line,) = [s for s in out.splitlines() if "CFAL_TIME" in s]
            t, v = map(float, line.split()[1:])
            times.append(checked_time(t))
            values.append(v)
            print(name, "NAS", t, v, flush=True)
        if len(set(values)) != 1:
            raise ValueError("inconsistent NAS residuals")
        data["runs"].append(
            dict(
                dataset=name,
                n=n,
                steps=steps,
                input_sha256=file_digest(rhs),
                executable_sha256=file_digest(exe),
                optimized=times,
                optimized_residual=values[0],
                nas_verified=True,
            )
        )
        save(args, data)


def link_worker(args, tmp, main, source, config, check):
    import runpy

    from compact import emit

    api = runpy.run_path(str(args.mech / "scripts/qualify-polybench-compact-call.py"))
    driver = args.mech / "target/release/examples/polybench_qualification"
    tmp.mkdir(exist_ok=True)
    path = tmp / "inputs.json"
    path.write_text(json.dumps(config))
    obj = tmp / "entry.o"
    meta = emit(driver, source, path, obj, False)
    decoded = emit(driver, source, path, tmp / "decoded.o", True)
    for info in (meta, decoded):
        check(info)
    if meta["object_sha256"] != decoded["object_sha256"]:
        raise ValueError("decoded object mismatch")
    shutil.copyfile(SUPPORT / main, tmp / "main.rs")
    shutil.copytree(api["RUNTIME"], tmp / "compact_runtime", dirs_exist_ok=True)
    cmd = [
        "rustc",
        "--edition=2024",
        "-C",
        "opt-level=3",
        "-C",
        "panic=abort",
        "-C",
        "link-arg=entry.o",
        "main.rs",
        "-o",
        "worker",
    ]
    subprocess.run(api["compact_runtime_link"](cmd, obj), cwd=tmp, check=True)
    return tmp / "worker", dict(
        object_sha256=meta["object_sha256"],
        driver_sha256=file_digest(driver),
        worker_sha256=file_digest(tmp / "worker"),
        source_sha256=file_digest(source),
        host_sha256=file_digest(SUPPORT / main),
    )


def check_pair(args, data):
    current = metadata(args, 1)
    if any(
        current[k] != data[k]
        for k in ("power", "cpu", "system", "mech_revision", "workers", "cfal")
    ):
        raise ValueError("Mech revision, machine or power source changed between runs")
    if any(len(r["optimized"]) != args.samples for r in data["runs"]):
        raise ValueError("mismatched sample counts")


def grid_mech(args):
    from grid import check_layout

    data = json.loads((args.work / "multigrid.json").read_text())
    if data["workers"] != 1 or data["cfal"] != REVISION or len(data["runs"]) != 3:
        raise ValueError("missing Fortran cases")
    check_pair(args, data)
    data["mech_started_utc"] = datetime.now(timezone.utc).isoformat()
    for row in data["runs"]:
        name, n, steps = row["dataset"], row["n"], row["steps"]
        tmp = args.work / "multigrid" / name
        rhs = tmp / "rhs.bin"
        if file_digest(rhs) != row["input_sha256"]:
            raise ValueError("different right-hand side")
        config = dict(
            B=dict(file=str(rhs), packed_le="f64", shape=[1, n**3]),
            size=dict(u64=n),
            iterations=dict(u64=steps),
        )
        worker, build = link_worker(
            args, tmp, "grid_worker.rs", ROOT / "multigrid-stencil.mec", config, check_layout
        )
        print(name, "linked", build["object_sha256"], flush=True)
        row.update(mech=[], build=build, peak_payload_bytes=0)
        with rhs.open("rb") as f:
            proc = subprocess.Popen(
                [worker, str(n), str(steps), str(args.samples)],
                stdin=f,
                stdout=subprocess.PIPE,
                text=True,
            )
            with proc:
                for line in proc.stdout:
                    i, t, v, peak = line.split()
                    if (
                        int(i) != len(row["mech"]) + 1
                        or not math.isfinite(float(v))
                        or row.get("mech_residual", float(v)) != float(v)
                    ):
                        raise ValueError("invalid Mech measurement")
                    row["mech"].append(checked_time(float(t)))
                    row["mech_residual"] = float(v)
                    row["optimized_matched"] = math.isclose(
                        float(v), row["optimized_residual"], rel_tol=1e-8, abs_tol=0
                    )
                    row["peak_payload_bytes"] = max(int(peak), row["peak_payload_bytes"])
                    print(name, "Mech", t, v, peak, row["optimized_matched"], flush=True)
                    save(args, data)
            if proc.returncode or len(row["mech"]) != args.samples:
                raise ValueError(f"{name} native process failed, status {proc.returncode}")


def check_hull_layout(meta, *, packed=False):
    coords, n = meta["inputs"]
    (out,) = meta["output_types"]
    u64 = dict(float=False, scalar_bytes=8, signed=False)
    cell = dict(float=not packed, scalar_bytes=4 if packed else 8, signed=False)
    if (
        meta["input_words"] != 7
        or meta["output_words"] != 6
        or [
            (
                bytes.fromhex(p["name"].removeprefix("mech-source-input-")).decode(),
                p["input_offset"],
                p["type"]["words"],
            )
            for p in (coords, n)
        ]
        != [("P", 0, 6), ("count", 6, 1)]
        or coords["type"]["kind"]["array_element"]["kind"] != cell
        or n["type"]["kind"] != u64
        or out["kind"]["array_element"]["kind"] != u64
    ):
        raise ValueError("unrecognized Quickhull ABI")


def frame_template():
    # Preserve a blank line between generated definitions and at the end of the unit.
    return (ROOT / "quickhull-framed.mec").read_text().rstrip() + "\n\n"


def framed_source(levels, template=None):
    """Reproduce the expanded source hashes in the historical hull runs."""
    # Expand only the traversal frame. Every level calls its child at one
    # source site. The dynamic stack at the bottom has no fixed depth limit.
    s = frame_template() if template is None else template.rstrip() + "\n\n"
    pre, rest = s.split("#Level(a<u64>", 1)
    block, tail = rest.split("#Bounds(n<u64>", 1)
    frame = "#Level(a<u64>" + block
    child = "#Walk"
    for i in range(levels):
        name = "#Level" + chr(65 + i)
        pre += frame.replace("#Level", name).replace("#Walk", child)
        child = name
    return pre + "#Bounds(n<u64>" + tail.replace("#Level", child)


def hull_worker(args, tmp, points, n, levels, *, template=None, packed=False):
    if not 1 <= levels <= 26:
        raise ValueError("expected between one and 26 inlined frames")
    source = tmp / "frames.mec"
    source.write_text(framed_source(levels, template))
    config = dict(P=dict(file=str(points), packed_le="u32", shape=[n, 2]), count=dict(u64=n))
    host = "packed_hull_worker.rs" if packed else "hull_worker.rs"
    return link_worker(args, tmp, host, source, config, lambda meta: check_hull_layout(meta, packed=packed))


def hull_mech(args):
    data = json.loads((args.work / "quickhull.json").read_text())
    if data["workers"] != 1 or data["cfal"] != REVISION or len(data["runs"]) != 3:
        raise ValueError("missing PBBS cases")
    check_pair(args, data)
    tmp = args.work / "quickhull"
    n = 100_000_000
    data.update(
        mech_started_utc=datetime.now(timezone.utc).isoformat(),
        levels=16,
        template_sha256=digest(frame_template().encode()),
    )
    worker, data["build"] = hull_worker(args, tmp, tmp / "circle/points.bin", n, data["levels"])
    print("linked", data["build"]["object_sha256"], flush=True)
    for row in data["runs"]:
        name = row["dataset"]
        folder = tmp / name
        path = folder / "points.bin"
        if row["n"] != n or file_digest(path) != row["input_sha256"]:
            raise ValueError("point input mismatch")
        with path.open("rb") as f:
            proc = subprocess.Popen(
                [worker, str(n), str(args.samples)],
                cwd=folder,
                stdin=f,
                stdout=subprocess.PIPE,
                text=True,
            )
            calls = []
            with proc:
                for line in proc.stdout:
                    print(name, "Mech", line.strip(), flush=True)
                    calls.append(line.split())
        if proc.returncode or [int(c[0]) for c in calls] != list(range(args.samples + 1)):
            raise ValueError(f"{name} native process failed, status {proc.returncode}")
        ref = (folder / "vertices-0.bin").read_bytes()
        buf = (folder / "mech-0.bin").read_bytes()
        if digest(ref) != row["optimized_sha256"] or any(
            (folder / f"mech-{i}.bin").read_bytes() != buf for i in range(1, args.samples + 1)
        ):
            raise ValueError("inconsistent hull")
        row.update(
            mech=[checked_time(float(c[1])) for c in calls[1:]],
            warmup=float(calls[0][1]),
            peak_payload_bytes=max(int(c[3]) for c in calls),
            mech_count=len(buf) // 4,
            mech_sha256=digest(buf),
            optimized_matched=ref == buf,
        )
        print(name, "exact index match", ref == buf, flush=True)
        save(args, data)


RUNNERS = {
    "nbody": nbody,
    "attention": attention,
    "quickhull": quickhull,
    "multigrid": multigrid,
    "grid-mech": grid_mech,
    "hull-mech": hull_mech,
}


if __name__ == "__main__":
    options = prepare()
    kernels = list(RUNNERS) if options.kernel == "all" else [options.kernel]
    for kernel in kernels:
        options.kernel = kernel
        RUNNERS[kernel](options)
