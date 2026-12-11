#!/usr/bin/env python3
"""Verify the individual frozen encoder packages and the final two-level archive."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
import tempfile


FROZEN_INPUTS = {
    6: {
        "source": "c3870253b78a1073b52159ce26502c6d3b0023db19950ec351a8051177f08ed2",
        "config": "362d5489a171f4b3d6d6219131ed239b38c9aa6a114350ece895b2a51c237e82",
        "limits": "ca79908e94926a7b667af65dde95abc45ffe827466dc5c67b7ca4ddacf54ea99",
    },
    12: {
        "source": "653597f08f889908c48610e90aa65e94a77847fb34500d0cc3a046f83cd3d299",
        "config": "30d16074a861a35cdab0306bcf1e0ae1e48fcd919edc7b448d9048e459c38348",
        "limits": "ab75b415e1769823dfa35c162bc051dcf180357e66de1768e0bbadf710f32840",
    },
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def record_digest(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check_range_revisions(inventory, revision):
    for loop in inventory["loops"]:
        source = loop["canonical_values"].get("Collection", {}).get("source", {})
        template = source.get("U64Range", {}).get("template")
        if template and "Lexical" in template["selected"]:
            require(template["revision"] == template["selected"]["Lexical"]["revision"] == revision,
                    "Lexical range revision differs from its document")


def package_files(package, recorded):
    names = set()
    for member in package.rglob("*"):
        require(not member.is_symlink(), f"Unexpected symlink {member}")
        if member.is_file():
            names.add(member.relative_to(package).as_posix())
    require(names == {"manifest.json", *recorded}, "Package member names differ from the manifest")
    for name, expected in sorted(recorded.items()):
        require(digest(package / name) == expected, f"Package member digest differs for {name}")


def verify_module(package, files, module, archive, member, base, source, pins):
    require(module["work_policy"] == module["contract_version"] == 9, "Expected v9 work and contract")
    require(module["transport_version"] == 2, "Unexpected module transport version")
    require(sorted(module["source_ports"]) == ["input", "output"], "Unexpected source ports")
    require(
        module["source_ports"][module["input_index"]] == "input"
        and module["source_ports"][module["prefix_index"]] == "output",
        "Input and prefix ports differ",
    )
    require(module["fixed_work"] > 0, "The module omitted its fixed work charge")
    object_bytes = subprocess.check_output(["ar", "p", str(archive), member])
    require(hashlib.sha256(object_bytes).hexdigest() == module["sha256"],
            f"Archived object differs for {member}")
    magic = b"MCCTRT09"
    require(object_bytes.count(magic) == 1, f"Expected one emitted v9 contract for {member}")
    contract = object_bytes.index(magic)
    for offset, expected in ((8, 9), (64, 9), (112, module["fixed_work"])):
        require(struct.unpack_from("<Q", object_bytes, contract + offset)[0] == expected,
                f"Emitted v9 contract differs from the binding for {member}")
    nodes, root, selected_fixed = struct.unpack_from("<QQQ", object_bytes, contract + 136)
    require(0 < nodes <= 2048 and root == nodes - 1, f"Invalid v9 work root for {member}")

    inputs = {"source": source, "config": "compiler.mcfg", "limits": "native-compile-limits.json"}
    for name, relative in inputs.items():
        require(files[base + relative] == pins[name], f"Frozen {name} differs for {member}")
    limits = read_json(package / (base + inputs["limits"]))
    report = read_json(package / (base + "checked-compiler-report.json"))
    provenance = read_json(package / (base + "source-provenance.json"))
    lexical = report["source_revision"]
    require(lexical.startswith("ProgramRevision(") and lexical.endswith(")"),
            f"Missing build revision for {member}")
    revision = json.loads(lexical.removeprefix("ProgramRevision(")[:-1])
    require(len(revision) == 32 and all(type(value) is int and 0 <= value < 256 for value in revision),
            f"Invalid document revision for {member}")
    check_range_revisions(report["checked_admission_inventory"], revision)
    require(provenance["program_revision"] == bytes(revision).hex(), f"Lexical revision differs for {member}")
    primary, = provenance["roots"]
    require(hashlib.sha256(bytes(primary["source_utf8_bytes"])).hexdigest() == pins["source"],
            f"Provenance source bytes differ for {member}")
    require(report["backend"] == "cranelift", "Expected Cranelift backend")
    entry = report["checked_admission_inventory"]["nested_byte_tables"]
    whole = entry["whole_entry"]
    require(whole["selected_code"] == "established" and whole["scopes"] > 0
            and entry["first_outstanding"] is None, f"Incomplete production certificate for {member}")
    last = report["object_attempts"][-1]
    require(last["status"] == "emitted", f"Object emission failed for {member}")
    ledger = last["checked_resources"]["production_selected"]
    require(selected_fixed == ledger["fixed"], f"Fixed selected work differs for {member}")
    require(0 < ledger["code"] <= limits["max_code_bytes"], f"Code limit differs for {member}")
    require(0 < ledger["stack"] == module["native_stack_bytes"] <= limits["max_stack_bytes"],
            f"Stack limit differs for {member}")
    require(all(ledger[field] > 0 for field in ("helpers", "memory", "copies")),
            f"Buffer ledger is incomplete for {member}")
    require(report["object_sizes"]["object_file_bytes"] == len(object_bytes),
            f"Object size differs for {member}")
    return {
        "source": whole,
        "code_bytes": ledger["code"],
        "stack_bytes": ledger["stack"],
        "object_sha256": module["sha256"],
        "work_policy": module["work_policy"],
        "serialized_work_nodes": nodes,
        "inventory_sha256": record_digest(report["checked_admission_inventory"]),
        "selected_resources_sha256": record_digest(last["checked_resources"]),
        "work_sha256": hashlib.sha256(object_bytes[contract + 112:contract + 160 + nodes * 24]).hexdigest(),
    }


def verify_package(package, compiler_hash, library, levels, pins, expected_archive=None):
    manifest = read_json(package / "manifest.json")
    combined = len(levels) == 2
    require(manifest["library"] == library, "Unexpected library name")
    require(manifest["schema"] == f"mech.compact-library-package.v{2 if combined else 1}",
            "Unexpected package schema")
    require(manifest["compiler_sha256"] == compiler_hash, "Standard CLI digest differs")
    require(manifest["target"] == "aarch64-apple-darwin", "Expected the M1 package target")
    files = manifest["files_sha256"]
    archive_name = f"lib/lib{library}.a"
    archive = package / archive_name
    archive_hash = digest(archive)
    require(files[archive_name] == archive_hash, "Archive bytes differ from the manifest")
    if expected_archive is not None:
        require(archive_hash == expected_archive, "Archive differs from the frozen direct build")
    package_files(package, files)
    summaries = {}
    if combined:
        require(manifest["archive_sha256"] == archive_hash, "Combined archive digest differs")
        require(manifest["default_level"] == 12 and set(manifest["levels"]) == {"6", "12"},
                "Expected Level 12 default and exactly Levels 6 and 12")
        require(manifest["levels"]["12"]["module"] == manifest["module"],
                "Default Level 12 binding differs")
    for level in levels:
        base = "levels/6/" if combined and level == 6 else ""
        member = "level6.o" if base else "program.o"
        source = "source.mec" if base else f"source/{library}.mec"
        binding = manifest["module"]
        if combined:
            row = manifest["levels"][str(level)]
            binding = row["module"]
            for key, expected in pins[level].items():
                require(row["inputs"][f"{key}_sha256"] == expected, f"Level {level} {key} pin differs")
            object_name = "levels/6/program.o" if base else "build/program.o"
            require(row["object"] == object_name and files[object_name] == binding["sha256"],
                    f"Level {level} packaged object differs")
        summaries[level] = verify_module(package, files, binding, archive, member, base, source, pins[level])
    return {"archive_sha256": archive_hash, "levels": summaries}


def test_rejection(package, compiler, frozen_archive, pins=FROZEN_INPUTS):
    arguments = (compiler, "mechdeflate", (6, 12), pins, frozen_archive)
    with tempfile.TemporaryDirectory(prefix="mechdeflate-package-tamper-") as temp:
        copy = Path(temp) / "package"
        shutil.copytree(package, copy)
        archive = copy / "lib/libmechdeflate.a"
        with archive.open("r+b") as data:
            first = data.read(1)
            data.seek(0)
            data.write(bytes([first[0] ^ 1]))
        try:
            verify_package(copy, *arguments)
        except ValueError as error:
            require(str(error) == "Archive bytes differ from the manifest", str(error))
        else:
            raise ValueError("Changed archive bytes were accepted")
        shutil.copyfile(package / "lib/libmechdeflate.a", archive)

        manifest_file = copy / "manifest.json"
        manifest = read_json(manifest_file)
        manifest["levels"]["6"]["module"]["work_policy"] = 8
        manifest_file.write_text(json.dumps(manifest))
        try:
            verify_package(copy, *arguments)
        except ValueError as error:
            require(str(error) == "Expected v9 work and contract", str(error))
        else:
            raise ValueError("Changed Level 6 work policy was accepted")
    report = read_json(package / "checked-compiler-report.json")
    revision = json.loads(report["source_revision"].removeprefix("ProgramRevision(")[:-1])
    inventory = report["checked_admission_inventory"]
    for loop in inventory["loops"]:
        source = loop["canonical_values"].get("Collection", {}).get("source", {})
        template = source.get("U64Range", {}).get("template")
        if template and "Lexical" in template["selected"]:
            template["selected"]["Lexical"]["revision"][0] ^= 1
            break
    try:
        check_range_revisions(inventory, revision)
    except ValueError as error:
        require(str(error) == "Lexical range revision differs from its document", str(error))
    else:
        raise ValueError("Changed lexical range revision was accepted")
    return ["changed archive byte", "changed Level 6 work policy", "changed lexical range revision"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay", type=Path)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("direct_package", type=Path)
    parser.add_argument("--archive-sha256")
    parser.add_argument("--negative-checks", action="store_true")
    parser.add_argument("--final-level6", action="store_true",
                        help="Require the final parser, its profile and its approved limits")
    args = parser.parse_args()
    pins = FROZEN_INPUTS
    if args.final_level6:
        verifier = Path(__file__).resolve().parent / "level6-final-source/verify-inputs.py"
        pins = {**FROZEN_INPUTS, 6: runpy.run_path(str(verifier))["LEVEL6"]}
    compiler_hash = digest(args.compiler)
    require((args.replay / "compiler.sha256").read_text().split()[0] == compiler_hash,
            "Frozen encoder replay used a different compiler")
    results = {"compiler_sha256": compiler_hash, "packages": {}}
    for label, library, levels in (
        ("level6", "mechdeflate_level6", (6,)),
        ("level12", "mechdeflate", (12,)),
        ("combined", "mechdeflate", (6, 12)),
    ):
        exit_status = (args.replay / f"{label}.exit").read_text().strip()
        require(exit_status == "0", f"{label} standard replay exited {exit_status}")
        results["packages"][label] = verify_package(args.replay / label, compiler_hash, library, levels, pins)
    results["packages"]["direct"] = verify_package(
        args.direct_package, compiler_hash, "mechdeflate", (6, 12), pins, args.archive_sha256
    )
    for level in (6, 12):
        standalone = results["packages"][f"level{level}"]["levels"][level]
        for name in ("combined", "direct"):
            combined = results["packages"][name]["levels"][level]
            for field in ("inventory_sha256", "selected_resources_sha256", "work_sha256"):
                require(standalone[field] == combined[field], f"{name} Level {level} differs in {field}")
    if args.negative_checks:
        results["rejected_mutations"] = test_rejection(
            args.direct_package, compiler_hash, results["packages"]["direct"]["archive_sha256"], pins
        )
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
