"""Seal or verify the M1 header and production resource proof replay."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import runpy

CASES = (
    ("frozen", "level6", "mechdeflate_level6", "level6", "level6.inputs.sha256"),
    ("frozen", "level12", "mechdeflate", "level12", "level12.inputs.sha256"),
    ("frozen", "combined", "mechdeflate", "combined", None),
    ("frozen", "tree", "huffman_tree_frontier", "tree", "tree.inputs.sha256"),
    ("scan-work", "build", "scan_work", "package", "inputs.sha256"),
    ("stored-writer", "build", "stored_writer_frontier", "package", "inputs.sha256"),
    ("dynamic-header", "build", "dynamic_header_writer_frontier", "package", "inputs.sha256"),
    ("literal-quad", "build", "literal_quad_writer_frontier", "package", "inputs.sha256"),
)


def read_bytes(path):
    if path.is_file():
        return path.read_bytes()
    return gzip.decompress(Path(str(path) + ".gz").read_bytes())


def sha(data):
    return sha256(data).hexdigest()


def input_hashes(file):
    return [line.split()[0] for line in file.read_text().splitlines()]


def checked_inventory(directory, stem, module, package, tools):
    stderr = read_bytes(directory / f"{stem}.stderr").decode()
    code = int((directory / f"{stem}.exit").read_text())
    report = tools["inventory"](stderr)
    first = report["nested_byte_tables"]["first_outstanding"]
    tools["refusal"](stderr, code, module, first)
    tools["require"](not (directory / package).exists(), f"{module}: refusal emitted a package")
    return tools["relocated_ranges"](report), first, code


def record(replay, qualification, archive):
    tools = runpy.run_path(str(qualification / "verify-tree-scan-slice.py"))
    checkpoint = runpy.run_path(str(qualification / "verify-tree-scan-checkpoint.py"))
    require = tools["require"]
    frozen = replay / "frozen"
    revision = (frozen / "compiler.revision").read_text().split()
    compiler, executable = checkpoint["receipt"](frozen / "compiler.sha256")
    if executable.is_file():
        require(checkpoint["file_sha256"](executable) == compiler,
                "recorded compiler file digest differs")
    require(int((replay / "frozen.exit").read_text()) == 0, "frozen capture exited unexpectedly")
    result = {"compiler": revision[0], "tree": revision[1], "cli_sha256": compiler, "cases": {}}
    for folder, stem, module, package, inputs in CASES:
        directory = replay / folder
        if folder != "frozen":
            require((directory / "compiler.revision").read_text().split() == revision
                    and input_hashes(directory / "compiler.sha256") == [compiler],
                    f"{module}: mismatched compiler")
        report, first, code = checked_inventory(directory, stem, module, package, tools)
        tables = report["nested_byte_tables"]
        case = {
            "exit": code,
            "first_outstanding": first,
            "stdout_sha256": sha(read_bytes(directory / f"{stem}.stdout")),
            "normalized_inventory_sha256": sha(json.dumps(
                report, sort_keys=True, separators=(",", ":")).encode()),
        }
        if inputs is not None:
            case["inputs_sha256"] = input_hashes(directory / inputs)
        for group in ("huffman_header_runs", "huffman_header_precode", "huffman_header_prices",
                      "huffman_header_item_writers", "huffman_header_length_writers",
                      "stored_block_writers", "literal_quad_writers",
                      "literal_token_terminals", "literal_output_prefixes"):
            case[group] = tables.get(group, [])
        resources = tables.get("production_resources", {})
        if resources:
            case["production_resources"] = {
                key: {
                    "bound_loop_scopes": sum(loop["invocation_visits"] is not None
                                             for loop in resource["loops"]),
                    "loop_scopes": len(resource["loops"]),
                    "locally_bounded_effects": sum(effect["proven_extent"] is not None
                                                   for effect in resource["effects"]),
                    "effects": len(resource["effects"]),
                    "first_unresolved_loop": resource["first_unresolved_loop"],
                    "first_unresolved_effect": resource["first_unresolved_effect"],
                    "selected_code": resource["selected_code"],
                }
                for key, resource in resources.items()
            }
        name = stem if folder == "frozen" else folder
        result["cases"][name] = case
        print(f"{name}: {first['backedge']} {first['reason']}")
    checkpoint["verify_witness"](frozen, archive)
    result["alphabet"] = {
        "archive_sha256": input_hashes(frozen / "alphabet-archive.sha256")[0],
        "inputs_sha256": input_hashes(frozen / "alphabet.inputs.sha256"),
        "report_sha256": sha((frozen / "alphabet-report.json").read_bytes()),
        "consumer": (frozen / "alphabet-consumer.log").read_text().strip(),
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay", type=Path)
    parser.add_argument("qualification", type=Path)
    parser.add_argument("expected", type=Path)
    parser.add_argument("--archive", type=Path, help="verify the retained archive bytes")
    parser.add_argument("--seal", action="store_true", help="create a separate immutable receipt")
    args = parser.parse_args()
    result = record(args.replay, args.qualification, args.archive)
    if args.seal:
        with args.expected.open("x") as output:
            json.dump(result, output, indent=2, sort_keys=True)
            output.write("\n")
    else:
        expected = json.loads(args.expected.read_text())
        if result != expected:
            raise SystemExit("replay differs from the sealed compiler or inventory")
        print("Verified the sealed compiler, lowered inventories, and alphabet package.")


if __name__ == "__main__":
    main()
