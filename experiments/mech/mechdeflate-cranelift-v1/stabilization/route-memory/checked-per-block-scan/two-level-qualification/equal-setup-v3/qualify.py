"""Freeze, collect and independently replay the equal-lifetime v3 decision."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import platform
from statistics import median
import struct
import subprocess
import sys

from build import HERE, MATCHED, sha

RECORDS = MATCHED.parent / "records/published.csv"
POLICIES = ("reuse", "fresh")
GROUPS = {"fixtures": 81, "silesia": 12, "alternating": 1}
ROTATION = (0, 1, 3, 2)


def require(test, msg):
    if not test:
        raise ValueError(msg)


def inventory():
    require(sha(RECORDS) == "58aacf08a0005d18895c5a5e5efde2f1ec29949696b2342a3af07a49357584fe",
            "reference identity")
    with RECORDS.open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["level"] = int(r["level"])
        n = int(r["input_bytes"])
        r.update(alt=n, rounds=4 if r["group"] == "silesia" else 12,
                 calls=max(1, min(512, 32768 // (n + 1))))
    for level in (6, 12):
        pair = [r for r in rows if r["level"] == level and r["case"] in ("eight-literals", "empty")]
        long, short = sorted(pair, key=lambda r: -int(r["input_bytes"]))
        require(short["prefix"] == long["prefix"] and short["input_bytes"] == "0", "pair")
        rows.append(dict(long, group="alternating", case="eight-literals+empty", alt=0, short=short))
    require(len(rows) == len(set((r["level"], r["group"], r["case"]) for r in rows))
            == 2 * sum(GROUPS.values()), "inventory")
    return rows


def packet(r, stage, files):
    if r["group"] == "silesia":
        src, pre = (stage/"silesia"/r["case"]).read_bytes(), b""
    else:
        f = files[r["case"].split("+")[0]]
        src, pre = (Path(f[key]).read_bytes() for key in ("input", "prefix"))
    for data, tag in ((src, "source"), (pre, "prefix")):
        require(hashlib.sha256(data).hexdigest() == r[tag], r["case"])
    return struct.pack("<7I", len(src), len(pre), int(r["capacity"]), r["level"],
                       r["alt"], r["rounds"], r["calls"]) + src + pre


def freeze(worker, compiler):
    receipt = json.loads((worker/"identity.json").read_bytes())
    require(sha(worker/"paired") == receipt["worker"], "worker")
    for name, digest in receipt["inputs"].items():
        require(sha(Path(name)) == digest, name)
    manifest, = [Path(p) for p in receipt["inputs"] if Path(p).name == "manifest.json"]
    require(json.loads(manifest.read_bytes())["compiler_sha256"] == sha(compiler), "compiler")
    return dict(protocol="equal-setup-v3", archive=receipt["archive"], worker=receipt["worker"],
                compiler=sha(compiler), identity=sha(worker/"identity.json"), cc=receipt["compiler"],
                rust=subprocess.check_output(["rustc", "-V"], text=True).strip(),
                machine=subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"],
                                                text=True).strip(),
                os=platform.platform(), sources={p.name: sha(p) for p in
                    [HERE/"paired.c", HERE/"build.py", HERE/"qualify.py", HERE/"PLAN.md", RECORDS]},
                shared=sha(MATCHED/"paired.c"))


def collect(folder, worker, stage, pin):
    require(sha(worker/"paired") == pin["worker"] and
            sha(worker/"identity.json") == pin["identity"], "wrong worker")
    files = {f["name"]: f for f in json.loads((stage/"fixtures.json").read_bytes())}
    folder.mkdir()
    with (folder/"raw.txt").open("xb") as out, (folder/"stderr.txt").open("xb") as err:
        with subprocess.Popen([worker/"paired"], stdin=subprocess.PIPE, stdout=out, stderr=err) as p:
            for row in inventory():
                p.stdin.write(packet(row, stage, files))
            p.stdin.close()
            require(p.wait() == 0, "worker failed")
    require(sha(worker/"paired") == pin["worker"], "worker changed")


def checks(lines, row, phase):
    result = {}
    for k, r in enumerate([row, row["short"]] if "short" in row else [row]):
        for role in range(4):
            actor = "c" if role >= 2 else "mech"
            fields = next(lines).split()
            require(fields[:4] == ["check", str(phase), str(k), str(role)] and len(fields) == 7,
                    "check order")
            cap, size, digest = fields[4:]
            require([size, digest] == [r[actor+"_bytes"], r[actor+"_sha"]]
                    and int(cap) >= int(size) + int(r["prefix_bytes"]), "stream or capacity")
            result[k,role] = (int(size) + int(r["prefix_bytes"]), int(cap))
    return result


def replay_case(lines, r):
    expected = ["case", str(r["level"]), r["input_bytes"], str(r["alt"]),
                r["prefix_bytes"], r["capacity"], r["source"], r["prefix"]]
    require(next(lines).split() == expected, "input or order")
    sizes = checks(lines, r, 0)
    samples = [[] for _ in range(4)]
    for i in range(r["rounds"]):
        for j, base in enumerate(ROTATION):
            role = (base + i) % 4
            fields = next(lines).split()
            require(fields[:4] == ["batch", str(i), str(j), str(role)] and len(fields) == 9,
                    "batch order")
            n, total, wall, cpu, starts = map(int, fields[4:])
            expected = (sizes[0,role][0] * ((n+1)//2) + sizes[int("short" in r),role][0] * (n//2))
            require(n == r["calls"] and total == expected and wall > 0 and cpu >= 0
                    and starts >= 0 and (role < 2 or starts == 0), "batch fields")
            samples[role].append((wall/n, cpu/n, 1+starts/n))
    require(checks(lines, r, 1) == sizes, "post-flight changed")
    for k, policy in enumerate(POLICIES):
        item = {key: r[key] for key in ("level", "group", "case", "input_bytes")}
        item["policy"] = policy
        for actor, role in (("mech", k), ("c", k+2)):
            elapsed, cpu, threads = zip(*samples[role])
            item[actor+"_ns"] = median(elapsed)
            item[actor+"_cpu_ns"] = median(cpu)
            item[actor+"_threads"] = max(threads)
        item["ratio"] = item["mech_ns"] / item["c_ns"]
        item["pass"] = item["ratio"] <= 1
        yield item


def verdict(rows):
    counts = []
    for lv, (group, n), policy in itertools.product((6, 12), GROUPS.items(), POLICIES):
        items = [r for r in rows if (r["level"], r["group"], r["policy"]) == (lv, group, policy)]
        require(len(items) == n, "incomplete results")
        counts.append((lv, group, policy, sum(r["pass"] for r in items), n))
    return counts, all(w == n for _, g, _, w, n in counts if g != "alternating")


def report(folder, plan):
    with (folder/"raw.txt").open() as f:
        rows = [item for r in inventory() for item in replay_case(f, r)]
        require(not f.read(), "extra rows")
    counts, passed = verdict(rows)
    with (folder/"ledger.csv").open("x") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with (folder/"README.md").open("x") as f:
        print("# Equal setup v3 ·", "PASS" if passed else "FAIL", file=f)
        print("\n|Level|Panel|Both reused|Both fresh|\n|---|---|---:|---:|", file=f)
        for a, b in zip(counts[::2], counts[1::2]):
            print(f"|{a[0]}|{a[1]}|{a[3]}/{a[4]}|{b[3]}/{b[4]}|", file=f)
        print(f'\n{plan["machine"]} · {plan["os"]} · {plan["rust"]} · {plan["cc"].splitlines()[0]}', file=f)
        print("\n[All cases, elapsed and process CPU ns per call, threads](ledger.csv) · "
              "[Raw batches](raw.txt) · [Scoring and alternating diagnostic](../../PLAN.md)", file=f)
        print("\nAlternating over the mean of fixed eight-byte and empty timings with reuse", file=f)
        for lv in (6,12):
            cases = {r["case"]:r for r in rows if r["level"] == lv and r["policy"] == "reuse"}
            for actor in ("mech_ns", "c_ns"):
                ratio = 2*cases["eight-literals+empty"][actor]/(cases["empty"][actor]+cases["eight-literals"][actor])
                print(f'\n* Level {lv} {actor[:-3]} {ratio:.3f}×', file=f)
    print((folder/"README.md").read_text())
    return 0 if passed else 1


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("freeze", "collect", "replay"))
    p.add_argument("plan", type=Path)
    p.add_argument("--worker", type=Path)
    p.add_argument("--compiler", type=Path)
    p.add_argument("--inputs", type=Path)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    if a.stage == "freeze":
        data = freeze(a.worker, a.compiler)
        with a.plan.open("x") as f:
            json.dump(data, f, sort_keys=True, indent=2)
            print(file=f)
    else:
        data = json.loads(a.plan.read_bytes())
        for name, digest in data["sources"].items():
            require(sha(RECORDS if name == RECORDS.name else HERE/name) == digest, name)
        require(sha(MATCHED/"paired.c") == data["shared"], "matched source")
        if a.stage == "collect":
            require(freeze(a.worker, a.compiler) == data, "unfrozen build or host")
            collect(a.output, a.worker, a.inputs, data)
        sys.exit(report(a.output, data))
