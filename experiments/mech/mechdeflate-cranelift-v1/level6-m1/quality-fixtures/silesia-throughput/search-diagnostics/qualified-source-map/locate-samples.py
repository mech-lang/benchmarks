"""Map reported instruction offsets to source sites on the qualified binary."""

from argparse import ArgumentParser
from bisect import bisect_right
from gzip import decompress
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("qualified", type=Path)
    parser.add_argument("source_cfg", type=Path)
    args = parser.parse_args()
    stage = args.stage
    native = stage/"native"
    binary = native/"worker"
    for filename in ("program.o", "worker"):
        assert (native/filename).read_bytes() == (args.qualified/filename).read_bytes()
    locations = json.loads((stage/"mapping/machine-source-ranges.json").read_text())
    cfg = json.loads(decompress(args.source_cfg.read_bytes()))
    sites = cfg["sites"]
    origins = json.loads((native/"metadata.json").read_text())["origins"]
    assert len(sites) == len(origins)
    assert all(site["site"] == index and site["origin"] == origins[index]
               for index, site in enumerate(sites))
    starts = [item["start"] for item in locations]
    assert starts == sorted(starts)
    pins = json.loads((stage/"samples/pins.json").read_text())
    assert len(pins["inputs"]) == 12 and pins["worker_sha256"] == sha256(binary.read_bytes()).hexdigest()
    symbols = subprocess.check_output(["nm", "-n", binary], text=True)
    exports = re.findall(r"^([0-9a-f]+) T _mech_compact_closed_v2$", symbols, re.M)
    assert len(exports) == 1
    native_start = int(exports[0], 16)
    assembly = subprocess.check_output(["otool", "-tvV", binary], text=True)
    instructions = {int(address, 16): operation for address, operation
                    in re.findall(r"^([0-9a-f]+)\t(.+)$", assembly, re.M)}

    report = {}
    for name in pins["inputs"]:
        sample = (stage/f"samples/{name}.sample.txt").read_text()
        graph = sample.partition("Call graph:\n")[2].partition("\nBinary Images:")[0]
        counts = {function: int(count) for function, count in re.findall(r"^\s+(\S+)  \(in worker\)\s+(\d+)$", graph, re.M)}
        groups = re.findall(r"(\d+) mech_compact_closed_v2  \(in worker\) \+ ([0-9,]+),\.\.\.", graph)
        assert groups and "mech_compact_closed_v2" in counts
        largest = max(((int(samples), addresses) for samples, addresses in groups), key=lambda item: item[0])
        offsets = [int(offset) for offset in largest[1].split(",")]
        records = []
        for offset in offsets:
            location_index = bisect_right(starts, offset) - 1
            location = locations[location_index] if location_index >= 0 else None
            site = sites[location["site"]] if location and offset < location["end"] and location["site"] < len(sites) else None
            records.append({"offset": offset, "source": site, "instruction": instructions[native_start + offset]})
        report[name] = {"sample_counts": counts, "largest_reported_root_group": largest[0],
                        "reported_offsets": records, "call_graph": graph}
        print(name, counts["mech_compact_closed_v2"])
        for record in records:
            site = record["source"]
            details = None if site is None else (site["site"], site["origin"], site["action"], site["terminator"])
            print(record["offset"], record["instruction"], details)
    (stage/"sampled-sources.json").write_text(json.dumps({"pins": pins, "files": report}, indent=2) + "\n")


if __name__ == "__main__":
    main()
