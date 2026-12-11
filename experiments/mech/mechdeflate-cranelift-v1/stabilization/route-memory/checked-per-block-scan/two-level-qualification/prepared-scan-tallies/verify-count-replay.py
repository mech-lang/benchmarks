from pathlib import Path
import json, os, shlex, subprocess, sys, time

folder = Path(sys.argv[1])
args = shlex.split((folder / "level6.command").read_text())
original = Path(args[2]).read_text()
module = Path(args[2]).name

def scoped(prefix, needle, new):
    start = original.index(prefix + "(")
    end = original.index("\n\n", start)
    body = original[start:end]
    assert body.count(needle) == 1, (prefix, needle)
    return original[:start] + body.replace(needle, new) + original[end:]

def wrong_length():
    begin = original.index("deflate-table-length-slots :=")
    end = original.index("\n", begin)
    row = original[begin:end]
    assert row.endswith("28u8]")
    return original[:begin] + row[:-5] + "27u8]" + original[end:]

def phase(root):
    value = json.loads((root / "report.json").read_text())
    coverage = value["checked_admission_inventory"]["nested_byte_tables"]["writer_action_coverage"]
    candidates = [x["Ok"]["counts"] for x in coverage["sliding_phases"].values()
                  if "Ok" in x and x["Ok"].get("counts") is not None]
    assert len(candidates) == 1, candidates
    return candidates[0]

matching = phase(folder / "level6")
assert "Ok" in matching, matching
print("source counts", matching, flush=True)

checks = [
    ("decoded", None, None),
    ("altered-seek-literal", scoped("level6-window-seek-full",
       "byte-readable(input, position)", "byte-readable(input, position + 1u64)"), "interior seek"),
    ("altered-lazy-observation", scoped("level6-reference-lazy-prepared",
       "count := observations + 1u64", "count := observations + 2u64"), "interior deferral"),
    ("altered-match-length-slot", wrong_length(), "actual length and distance symbols"),
]
for name, source, message in checks:
    if len(sys.argv) > 2 and name not in sys.argv[2:]:
        continue
    out = folder / name
    out.mkdir(exist_ok=True)
    case = args.copy()
    case[-2] = str(out)
    if source is not None:
        case[-1] = "source"
        path = out / module
        path.write_text(source)
        case[2] = str(path)
    else:
        case[-1] = "bytecode"
    (out / "command").write_text(shlex.join(case) + "\n")
    before = time.monotonic()
    with (out / "run.log").open("wb") as log:
        result = subprocess.run(case, stdout=log, stderr=subprocess.STDOUT)
    print(name, "status", result.returncode, "wall s", round(time.monotonic() - before, 3), flush=True)
    if result.returncode:
        print((out / "run.log").read_text()[-2400:], flush=True)
        sys.exit(result.returncode)
    proof = phase(out)
    if source is not None:
        assert "Err" in proof and message in proof["Err"][1], (name, proof)
    else:
        assert proof == matching
        assert (out / "diagnostic.o").read_bytes() == (folder / "level6/diagnostic.o").read_bytes()
    print(name, proof, flush=True)
