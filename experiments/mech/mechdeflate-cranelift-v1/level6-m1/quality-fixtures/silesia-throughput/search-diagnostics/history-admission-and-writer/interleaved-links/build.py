"""Build a Level 6 encoder with both current-position gaps in one word."""

from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from shutil import copyfile
from subprocess import STDOUT, run


def replace(source, before, after, count=1):
    assert source.count(before) == count, before
    return source.replace(before, after)


def interleave(source):
    source, count = re.subn(r"\b(links|link-row)<\[u16\]:1,98304>", r"\1<[u32]:1,65536>", source)
    assert count == 40
    source = replace(source, "level6-seeded-history(seed<bool>)", """level6-window-zero-links() => (out<[u32]:1,65536>) :=
  out := [0u32 | i <- 0u64..=65535u64].

level6-seeded-history(seed<bool>)""")
    source = replace(source, "links: level6-window-zero-row()", "links: level6-window-zero-links()")
    source = replace(source, """level6-window-slot3(position<u64>) => (out<u64>) :=
  out := bits/wrapping-add(65537u64, bits/and(position, 32767u64)).

""", "")
    source = replace(source, """  distances[level6-window-slot4(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous4))
  distances[level6-window-slot3(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous3))""",
                     """  gap4 := bits/wrapping-sub(ordinal, previous4)
  gap3 := bits/wrapping-sub(ordinal, previous3)
  distances[level6-window-slot4(position)] = bt-pack-entry(gap4, gap3)""")
    source = replace(source, "bt-word16(links[level6-window-slot4(position)])",
                     "bits/and(bt-word32(links[level6-window-slot4(position)]), 65535u64)")
    source = replace(source, """  previous := level6-window-current(link-row, position)
  short-distance := (floor < 4u64? | true => bt-word16(link-row[level6-window-slot3(position)]) | false => 32768u64)""",
                     """  gaps := bt-word32(link-row[level6-window-slot4(position)])
  previous := bits/and(gaps, 65535u64)
  short-distance := bits/shift-right-wrap(gaps, 16u64)""", count=2)
    assert "level6-window-slot3" not in source
    return source


def hash_files(files):
    return {name: sha256(path.read_bytes()).hexdigest() for name, path in files.items()}


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    current = json.loads((stage / "starting-qualification.json").read_text())
    control = root / "packed-history-encoder/source-control"
    control_pins = json.loads((control / "build-pins.json").read_text())
    source = Path(current["source"])
    settings = Path(current["unweighted_compiler_settings"])
    driver = Path(current["compiler_driver"])
    suite = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    library = lab.parent / "compiler/libraries/mechdeflate"
    pinned_inputs = {
        "original": source, "settings": settings, "driver": driver,
        "host": lab / "fixture-host.o", "runtime": lab / "fixture-mech.a",
        "allocator": suite / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o",
        "shared": library / "mechdeflate.mec", "assembler": library / "assemble-level6.py",
        "planner": lab / "quality-round/row-geometry/plan",
    }
    inherited = hash_files(pinned_inputs)
    assert all(control_pins[name] == digest for name, digest in inherited.items())
    assert hash_files({"worker": control / "worker"})["worker"] == control_pins["worker"]
    out = stage / "interleaved"
    out.mkdir()
    fragment, encoder = out / "fragment.mec", out / "encoder.mec"
    fragment.write_text(interleave(source.read_text()))
    assemble = run_path(str(pinned_inputs["assembler"]))["assemble"]
    encoder.write_bytes(assemble(pinned_inputs["shared"].read_bytes(), fragment.read_bytes())
                        .replace(b"<[u8]>", b"<[u8]:1,_>"))
    copyfile(settings, out / "compiler.mcfg")
    program = out / "program.mecb"
    with (out / "plan.log").open("w") as log:
        run([pinned_inputs["planner"], encoder, program], cwd=lab, stdout=log, stderr=STDOUT, check=True)
    native = out / "native"
    with (out / "emit.log").open("w") as log:
        run(["python3", "-B", driver.parent / "emit.py", out, native, "--driver", driver],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    worker = out / "worker"
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             pinned_inputs["host"], pinned_inputs["runtime"], native / "program.o", pinned_inputs["allocator"],
             "-o", worker], cwd=lab, stdout=log, stderr=STDOUT, check=True)
    outputs = hash_files({"fragment": fragment, "encoder": encoder, "program": program,
                          "object": native / "program.o", "worker": worker})
    (out / "build-pins.json").write_text(json.dumps(
        {**inherited, **outputs, "source_control": control_pins["worker"]}, indent=2) + "\n")
    print(worker)


if __name__ == "__main__":
    main()
