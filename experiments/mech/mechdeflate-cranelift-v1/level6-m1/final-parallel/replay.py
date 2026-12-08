"""Rebuild the recorded Mech worker and verify both actors on the pinned inputs."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from subprocess import run
import struct
import sys
import tarfile


def digest(path):
    with path.open("rb") as stream:
        result = sha256()
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            result.update(chunk)
        return result.hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def sections(path):
    data = path.read_bytes()
    assert data[:4] == b"\xcf\xfa\xed\xfe", path
    count = struct.unpack_from("<I", data, 16)[0]
    offset = 32
    result = {}
    for _ in range(count):
        command, size = struct.unpack_from("<II", data, offset)
        if command == 0x19:
            section_count = struct.unpack_from("<I", data, offset + 64)[0]
            for index in range(section_count):
                section_offset = offset + 72 + index * 80
                name, segment, address, length, start, align, _, _, flags = struct.unpack_from(
                    "<16s16sQQIIIII", data, section_offset
                )
                assert not start or start + length <= len(data)
                content = sha256(data[start:start + length]).hexdigest() if start else None
                result[(segment, name)] = (address, length, align, flags, content)
        offset += size
    return result


def rebuild(results, bundle, output):
    manifest = read(results / "build-summary.json")
    recorded = manifest["runs"]["retained"]
    source = output / "native-source"
    source.mkdir()
    with tarfile.open(results / "rebuild-inputs.tar.gz") as archive:
        assert sorted(archive.getnames()) == sorted(manifest["sources"])
        archive.extractall(source, filter="data")
    for name, checksum in manifest["sources"].items():
        assert digest(source / name) == checksum, name
    candidate = output / "rebuilt"
    build = source / recorded["chunk_code"] / "build.py"
    run([
        sys.executable, "-B", build, candidate, *recorded["compile_args"],
        "--base-artifact", bundle / "serial-parent", "--fixture-runtime", bundle / "link/fixture-mech.a",
        "--allocator", bundle / "link/mimalloc-2.1.7.o",
        "--recorded-source-prefix", recorded["recorded_source"],
    ], check=True)
    rebuilt = read(candidate / "build-pins.json")
    for key in ("host", "native_object"):
        assert rebuilt[key] == recorded["build"][key], key
    for name in ("worker", "libprobe_fixture.dylib", "libfrozen_fixture.dylib"):
        assert sections(candidate / name) == sections(bundle / "actors/mech" / name), name
    return candidate / "worker"


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("silesia", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--time", action="store_true")
    args = cli.parse_args()
    here = Path(__file__).resolve().parent
    results = here.parent / "quality-fixtures/silesia-throughput/search-diagnostics/token-packets"
    measure = here.parent / "fixture-parity/measure.py"
    pins = read(here / "pins.json")
    input_bundle = here / "replay-inputs.tar.gz"
    assert digest(input_bundle) == pins["archive_sha256"]
    assert digest(here / "fixture-index.json") == pins["fixture_index_sha256"]
    assert digest(here / "compiler-worktree.patch") == pins["worktree_patch_sha256"]
    assert digest(measure) == read(results / "plan.json")["file_sha256"]["harness"]
    output = args.output.resolve()
    output.mkdir()
    bundle = output / "inputs"
    bundle.mkdir()
    with tarfile.open(input_bundle) as archive:
        names = archive.getnames()
        assert len(names) == len(set(names)) and set(names) == set(pins["file_sha256"])
        archive.extractall(bundle, filter="data")
    for name, checksum in pins["file_sha256"].items():
        assert digest(bundle / name) == checksum, name
    inputs = bundle / "inputs"
    rebuilt = rebuild(results, bundle, output)
    actors = {"mech": bundle / "actors/mech/worker", "libdeflate": bundle / "actors/libdeflate"}

    fixture_cases = read(here / "fixture-index.json")
    for case in fixture_cases:
        for key in ("input", "prefix"):
            case[key] = str(inputs / case[key])
    fixture_index = output / "fixtures.json"
    fixture_index.write_text(json.dumps(fixture_cases, indent=2) + "\n")
    source_corpus = args.silesia.resolve()
    corpus_manifest = inputs / "silesia-corpus.json"
    corpus = output / "silesia"
    corpus.mkdir()
    (corpus / "corpus.json").write_bytes(corpus_manifest.read_bytes())
    prefix = corpus / "empty-prefix"
    prefix.write_bytes(b"")
    cases = []
    for name, row in read(corpus_manifest)["files"].items():
        data = corpus / name
        data.symlink_to(source_corpus / name)
        cases.append({"name": name, "input": str(data), "prefix": str(prefix), "prefix_bytes": 0,
                      "capacity": 0, "input_bytes": row["bytes"], "input_sha256": row["sha256"]})
    verify = run_path(str(measure))["verify"]
    computed = {
        suite: {case["name"]: verify(case, actors) for case in inventory}
        for suite, inventory in (("fixtures", fixture_cases), ("silesia", cases))
    }
    assert computed == read(results / "verified.json")
    (output / "verified.json").write_text(json.dumps(computed, indent=2) + "\n")
    for suite, inventory in (("fixtures", fixture_cases), ("silesia", cases)):
        for case in inventory:
            assert verify(case, {"mech": rebuilt})["mech"] == computed[suite][case["name"]]["mech"]
    print("Verified the rebuilt executable sections and matched all 93 recorded streams.", flush=True)
    if args.time:
        run([sys.executable, "-B", results / "confirm.py", measure, fixture_index, corpus,
             *actors.values(), output / "timed"], check=True)


if __name__ == "__main__":
    main()
