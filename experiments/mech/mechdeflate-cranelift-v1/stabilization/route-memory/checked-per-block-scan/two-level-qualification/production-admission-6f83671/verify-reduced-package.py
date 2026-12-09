#!/usr/bin/env python3
"""Verify the bytes and selected production report for a reduced archive."""

import argparse
import hashlib
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def verify(package, compiler, source, config, limits, library, archive=None):
    manifest = json.loads((package / "manifest.json").read_text())
    files = manifest["files_sha256"]
    archive_name = f"lib/lib{library}.a"
    actual_archive = digest(archive or package / archive_name)
    require(files[archive_name] == actual_archive, "Archive bytes differ from the manifest")
    require(manifest["library"] == library, "Unexpected library identity")
    require(manifest["compiler_sha256"] == digest(compiler), "Standard CLI digest differs")
    for name, recorded in files.items():
        member = Path(name)
        require(not member.is_absolute() and ".." not in member.parts, "Unsafe package member")
        require(digest(package / member) == recorded, f"Package member digest differs for {name}")
    for member, actual in [
        (f"source/{source.name}", source),
        ("compiler.mcfg", config),
        ("native-compile-limits.json", limits),
    ]:
        require(files[member] == digest(actual), f"Frozen input digest differs for {member}")
    module = manifest["module"]
    require(module["work_policy"] == module["contract_version"] == 9, "Expected work policy and contract v9")
    report = json.loads((package / "checked-compiler-report.json").read_text())
    entry = report["checked_admission_inventory"]["nested_byte_tables"]["whole_entry"]
    require(entry["selected_code"] == "established", "Selected production certificate is incomplete")
    last = report["object_attempts"][-1]
    require(last["status"] == "emitted", "Object emission failed")
    selected = last["checked_resources"]["production_selected"]
    require(selected["code"] > 0 and selected["stack"] == module["native_stack_bytes"],
            "Selected code or stack differs")
    require(selected["helpers"] > 0 and selected["memory"] > 0 and selected["copies"] > 0,
            "Reduced selected buffer ledger is incomplete")
    return actual_archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("config", type=Path)
    parser.add_argument("limits", type=Path)
    parser.add_argument("library")
    args = parser.parse_args()
    print(verify(**vars(args)))


if __name__ == "__main__":
    main()
