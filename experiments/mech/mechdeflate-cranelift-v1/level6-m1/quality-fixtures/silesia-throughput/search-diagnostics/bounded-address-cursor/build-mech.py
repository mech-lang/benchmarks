"""Generate cursor-based variants of the exact Level 6 predecessor walk."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


WALK = """// The entry and every successor are within the admitted input window.
// A predecessor gap decreases the cursor while leaving the byte offset fixed.
#WindowSuffix(links<[u16]:1,98304>, input<[u8]>, origin<u64>, bias<u64>, oldest<u64>, key<u32>, tail-key<u32>, start<u64>, depth<u64>) => <u64>
  | :Read(cursor<u64>, attempts<u64>)
  | :Choose(cursor<u64>, attempts<u64>, gap<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowSuffix(links, input, origin, bias, oldest, key, tail-key, start, depth) -> :Read(start, depth)
  :Read(cursor, attempts)
    | * -> {
        gap := level6-window-current(links, PRIOR)
        ending := prefix-readable(input, SUFFIX)
      } -> :Choose(cursor, attempts, gap, ending)
  :Choose(cursor, attempts, gap, ending)
    | level6-window-compares-prefix(input, PRIOR, key, tail-key, ending) -> :Done(level6-reference-found(bits/wrapping-sub(origin, cursor), attempts))
    | attempts <= 1u64 || gap == 0u64 -> :Done(0u64)
    | gap > bits/wrapping-sub(cursor, oldest) -> :Done(0u64)
    | * -> :Read(bits/wrapping-sub(cursor, gap), bits/wrapping-sub(attempts, 1u64))
  :Done(word) => word.

"""


ENTRY = """level6-window-suffix(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  limit := bt-minimum(position, 32767u64)
  oldest := bits/wrapping-sub(ORIGIN, limit)
  bias := bits/wrapping-sub(suffix-at, position)
  cursor := bits/wrapping-sub(ORIGIN, distance)
  live := distance != 0u64 && distance <= limit
  out := (live?
    | true => #WindowSuffix(links, input, ORIGIN, bias, oldest, key, tail-key, cursor, attempts)
    | false => 0u64).

"""


def transform(source, suffix_cursor):
    prefix_at = "bits/wrapping-sub(cursor, bias)" if suffix_cursor else "cursor"
    suffix_at = "cursor" if suffix_cursor else "bits/wrapping-add(cursor, bias)"
    origin = "suffix-at" if suffix_cursor else "position"
    walk = WALK.replace("PRIOR", prefix_at).replace("SUFFIX", suffix_at)
    entry = ENTRY.replace("ORIGIN", origin)
    start = source.index("#WindowSuffix(links<")
    end = source.index("level6-window-prefix(links<", start)
    source = source[:start] + walk + source[end:]
    start = source.index("level6-window-suffix(links<")
    end = source.index("// Moving both sides", start)
    return source[:start] + entry + source[end:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("prefix-cursor", "suffix-cursor"))
    args = cli.parse_args()

    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    current = json.loads((root / "latest-qualified.json").read_text())
    control = Path(current["source"])
    driver = Path(current["compiler_driver"])
    compiler = driver.parent
    settings = Path(current["artifact"]) / "compiler.mcfg"
    out = stage / args.mode
    out.mkdir(exist_ok=True)
    source = transform(control.read_text(), suffix_cursor=args.mode == "suffix-cursor")
    (out / "fragment.mec").write_text(source)
    library = lab.parent / "compiler/libraries/mechdeflate"
    assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
    encoder = out / "encoder.mec"
    encoder.write_bytes(assemble((library / "mechdeflate.mec").read_bytes(), source.encode())
                        .replace(b"<[u8]>", b"<[u8]:1,_>"))
    copy2(settings, out / "compiler.mcfg")
    with (out / "plan.log").open("w") as log:
        run([lab / "quality-round/row-geometry/plan", encoder, out / "program.mecb"], cwd=lab,
            stdout=log, stderr=STDOUT, check=True)
    native = out / "native"
    with (out / "emit.log").open("w") as log:
        run(["python3", "-B", compiler / "emit.py", out, native, "--driver", driver],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    allocator_home = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = allocator_home / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator,
             "-o", out / "worker"], cwd=lab, stdout=log, stderr=STDOUT, check=True)
    pins = {key: sha256(path.read_bytes()).hexdigest() for key, path in {
        "source": control, "driver": driver, "settings": settings, "canonical": out / "program.mecb",
        "program": native / "program.o", "worker": out / "worker", "control": Path(current["worker"]),
    }.items()}
    (out / "build-pins.json").write_text(json.dumps(pins, indent=2) + "\n")
    print(out / "worker", flush=True)


if __name__ == "__main__":
    main()
