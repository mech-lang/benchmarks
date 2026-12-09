"""Verify the standard CLI's emitted v9 row-join package and C11 result."""

from argparse import ArgumentParser
from hashlib import file_digest
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def read(path):
    return json.loads(path.read_text())


def verify(replay, package=None, archive=None):
    run = replay / "source"
    package = package or run / "relocated/package"
    name = "lib/libproduction_row_join.a"
    manifest = read(package / "manifest.json")
    binary = digest(archive or package / name)
    require((run / "build.exit").read_text().strip() == "0", "Standard source build failed")
    require(manifest["files_sha256"][name] == binary, "Archive bytes disagree with the manifest")
    require((run / "archive.sha256").read_text().split()[0] == binary, "Relocation archive digest differs")
    for path, expected in manifest["files_sha256"].items():
        rel = Path(path)
        require(not rel.is_absolute() and ".." not in rel.parts, "Invalid package member path")
        require(digest(package / rel) == expected, f"Package member digest differs for {path}")
    module = manifest["module"]
    require(module["work_policy"] == module["contract_version"] == 9 and
            module["source_ports"] == ["output", "input"] and module["mutation_sites"] == 0,
            "Archive did not bind the production row contract")
    pins = [line.split()[0] for line in (replay / "inputs.sha256").read_text().splitlines()]
    require(pins[0] == manifest["compiler_sha256"], "Compiler differs from the standard CLI")
    require(pins[1:] == [manifest["files_sha256"][name] for name in
                         ("source/production_row_join.mec", "compiler.mcfg", "native-compile-limits.json")],
            "Packaged source, profile or limits differ")
    report = read(package / "checked-compiler-report.json")
    entry = report["checked_admission_inventory"]["nested_byte_tables"]["whole_entry"]
    require(entry == {"source_certificate": "row_concatenation", "selected_code": "established"},
            "Complete row-join certificate is missing")
    attempt = report["object_attempts"][-1]
    require(attempt["status"] == "emitted", "Selected code was not emitted")
    selected = attempt["checked_resources"]["production_selected"]
    require(selected["copies"] == 2 and selected["helpers"] >= 3 and selected["memory"] >= 14,
            "Selected effect ledger is incomplete")
    require(selected["stack"] == module["native_stack_bytes"] and selected["code"] > 0,
            "Selected stack or code limits differ")
    values = []
    for op, left, right in selected["expressions"]:
        if op == 0:
            value = left
        elif op == 1:
            require(right == 5, "Work input is not a byte row")
            value = (3, 96)[left]
        else:
            a, b = values[left], values[right]
            value = {2: lambda: a + b, 3: lambda: a * b, 4: lambda: min(a, b), 5: lambda: max(a, b)}[op]()
        values.append(value)
    observed = re.fullmatch(r"v9 copies and publication verified at work (\d+) and backing (\d+)\n",
                            (run / "consumer.log").read_text())
    require(observed is not None and int(observed[2]) > 0, "Outside C11 result is missing")
    require(module["fixed_work"] + values[selected["root"]] == int(observed[1]),
            "C11 boundary disagrees with selected work")
    for leaf in ("consumer", "consumer.map"):
        expected, = [line.split()[0] for line in (run / "consumers.sha256").read_text().splitlines()
                     if Path(line.split(maxsplit=1)[1]).name == leaf]
        require(expected == digest(run / leaf), f"C11 {leaf} changed after linking")
    require(Path(name).name.encode() in (run / "consumer.map").read_bytes(), "C11 link omitted the archive")
    return {"archive_sha256": binary, "consumer_sha256": digest(run / "consumer"),
            "compiler_sha256": pins[0], "module": module, "selected": selected,
            "work_threshold": int(observed[1]), "heap_threshold": int(observed[2])}


def reject_tampering(replay):
    original = replay / "source/relocated/package"
    with TemporaryDirectory() as folder:
        path = Path(folder) / "wrong.a"
        path.write_bytes(b"unrelated artifact")
        try:
            verify(replay, archive=path)
        except ValueError as error:
            require(str(error) == "Archive bytes disagree with the manifest", "Wrong archive failure")
        else:
            raise AssertionError("Verifier accepted unrelated archive bytes")

        package = Path(folder) / "package"
        package.mkdir()
        for source in original.iterdir():
            if source.name not in {"manifest.json", "checked-compiler-report.json"}:
                (package / source.name).symlink_to(source)
        report_path = package / "checked-compiler-report.json"
        report = read(original / report_path.name)
        report["object_attempts"][-1]["checked_resources"]["production_selected"]["copies"] = 1
        report_path.write_text(json.dumps(report))
        manifest = read(original / "manifest.json")
        manifest["files_sha256"][report_path.name] = digest(report_path)
        (package / "manifest.json").write_text(json.dumps(manifest))
        try:
            verify(replay, package=package)
        except ValueError as error:
            require(str(error) == "Selected effect ledger is incomplete", "Wrong selection failure")
        else:
            raise AssertionError("Verifier accepted an incomplete selected ledger")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("replay", type=Path)
    parser.add_argument("--negative", action="store_true")
    args = parser.parse_args()
    replay = args.replay.resolve()
    result = verify(replay)
    if args.negative:
        reject_tampering(replay)
        result["tamper_checks"] = ["wrong-archive-bytes", "missing-selected-copy-with-matching-digest"]
    print(json.dumps(result, indent=2))
