from hashlib import sha256
from pathlib import Path
from statistics import median
from contextlib import ExitStack
import json
import os
import subprocess
import sys
import zlib

out, refs, old12, public, old_peer = map(Path, sys.argv[1:])
out.mkdir()
cases = json.loads((refs / "level12-fixture-stage/fixtures.json").read_text())
oracles = json.loads((refs / "level6/verified.json").read_text())
expected12 = json.loads((refs / "level12-reference.json").read_text())
old6 = refs / "level6/inputs/actors/mech/worker"

def digest(blob):
    return sha256(blob).hexdigest()

def process(stack, args, label, ready=None):
    log = stack.enter_context((out / f"{label}.stderr").open("wb"))
    proc = stack.enter_context(subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log))
    if ready:
        assert proc.stdout.readline() == ready, (label, proc.poll())
    return proc

def send(proc, command):
    proc.stdin.write(command)
    proc.stdin.flush()

def check_mech(raw, case, level):
    prefix, data = case["prefix_data"], case["data"]
    assert raw.startswith(prefix)
    suffix = raw[len(prefix):]
    name, suite = case["name"], case["suite"]
    if level == 6:
        expected = oracles[suite][name]["mech"]
    elif suite == "silesia":
        expected = expected12["silesia_independent_inflation"][name]["F"]
    else:
        assert digest(raw) == case["expected_sha256"]
        expected = {"sha256": digest(suffix), "bytes": case["raw_bytes"]}
    assert {"bytes": len(suffix), "sha256": digest(suffix)} == expected, (level, name, len(suffix))
    check_stream(suffix, data)

def check_stream(raw, data):
    inflater = zlib.decompressobj(-15)
    assert inflater.decompress(raw) + inflater.flush() == data
    assert inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail

def case_data(case, suite):
    data = Path(case["input"]).read_bytes()
    assert digest(data) == case["input_sha256"]
    return {**case, "suite": suite, "data": data, "prefix_data": Path(case["prefix"]).read_bytes()}

def public_call(proc, case, level, slot):
    send(proc, f'{case["input"]} {case["prefix"]} {case["capacity"]} {slot}\n'.encode())
    ns_m, ns_c, size_m, size_c, cpu_m, cpu_c = map(int, proc.stdout.readline().split())
    m, c = proc.stdout.read(size_m), proc.stdout.read(size_c)
    assert len(m) == size_m and len(c) == size_c
    check_mech(m, case, level)
    prefix = case["prefix_data"]
    assert c.startswith(prefix)
    suffix = c[len(prefix):]
    check_stream(suffix, case["data"])
    if level == 6:
        expected = oracles[case["suite"]][case["name"]]["libdeflate"]
    elif case["suite"] == "silesia":
        expected = expected12["silesia_independent_inflation"][case["name"]]["libdeflate"]
    else:
        assert c == m
        expected = {"bytes": len(suffix), "sha256": digest(suffix)}
    assert {"bytes":len(suffix), "sha256":digest(suffix)} == expected
    return {"public": ns_m, "public_libdeflate": ns_c,
            "public_thread_cpu": cpu_m, "public_libdeflate_thread_cpu": cpu_c,
            "public_first": "libdeflate" if slot else "mech"}

def fixture12_call(proc, case):
    send(proc, b"N")
    row = json.loads(proc.stdout.readline())
    assert row["case"] == case["name"] and row["exact_reference"]
    assert row["independent_inflation"] and row["input_alias_unchanged"] and row["borrowed_output_alias_unchanged"]
    return round(row["seconds"]*1e9), row

def fixture6_verify(path, case):
    raw = subprocess.check_output([str(path),case["input"],case["prefix"],str(case["capacity"]),"--verify"])
    check_mech(raw, case, 6)

def thin6_call(proc, case):
    send(proc, b"1\n")
    ns, size = map(int, proc.stdout.readline().split())
    assert size == oracles[case["suite"]][case["name"]]["mech"]["bytes"] + len(case["prefix_data"])
    return ns

def thin12_silesia_call(proc, case, role):
    send(proc, b"N")
    ns, size = map(int, proc.stdout.readline().split())
    expected = expected12["silesia_independent_inflation"][case["name"]][role]
    assert size == expected["bytes"]
    return ns

# All fixtures get a correctness call and two retained samples in swapped order.
# The historical actor and its own boundary are measured alongside the public pair.
rows = []
with (out / "fixtures.jsonl").open("w") as raw:
    for level in (6,12):
        with ExitStack() as active:
            pack = process(active,[public,str(level)],f"public-l{level}")
            if level == 12:
                thin = process(active,[old12/"bound/mech-worker",old12/"bound/metadata.json",refs/"level12-fixture-stage/fixtures.json"],"old-l12",b"SESSION_READY\n")
            for index, item in enumerate(cases):
                case = case_data(item, "fixtures")
                if level == 12:
                    send(thin, f"C\t{index}\t2\n".encode())
                    assert thin.stdout.readline() == f'CASE_READY\t{case["name"]}\n'.encode()
                with ExitStack() as local:
                    if level == 6:
                        fixture6_verify(old6, case)
                        thin = process(local, [old6, case["input"], case["prefix"], str(case["capacity"])], "old-l6", b"READY\n")
                    row = {"case":case["name"],"level":level,"length":len(case["data"]),"warm":{},"samples":[]}
                    def observe(role, slot):
                        if role == "public":
                            return public_call(pack, case, level, slot)
                        if level == 12:
                            ns, detail = fixture12_call(thin, case)
                            return {"historical":ns, "historical_detail":detail}
                        return {"historical":thin6_call(thin,case)}
                    roles = ["historical","public"] if index % 2 else ["public","historical"]
                    for role in roles:
                        row["warm"].update(observe(role,index%2))
                    for iteration, order in enumerate((roles,roles[::-1])):
                        sample = {"order":order}
                        for role in order:
                            sample.update(observe(role, (index + iteration + 1)%2))
                        row["samples"].append(sample)
                    if level == 12:
                        _, detail=fixture12_call(thin,case)
                        assert detail["profile"] and thin.stdout.readline() == f'CASE_DONE\t{case["name"]}\n'.encode()
                    else:
                        send(thin,b"0\n")
                        assert thin.wait()==0
                    raw.write(json.dumps(row,separators=(",",":"))+"\n")
                    raw.flush()
                    rows.append(row)
            if level == 12:
                send(thin,b"Q\n")
                assert thin.wait() == 0
            pack.stdin.close()
            assert pack.wait()==0

# One historical and one public warmup, followed by four balanced observations.
xray = case_data({"name":"x-ray","input":str(refs/"silesia/x-ray"),"prefix":str(refs/"level6/silesia/empty-prefix"),"capacity":0,
                  "input_sha256":json.loads((refs/"silesia/corpus.json").read_text())["files"]["x-ray"]["sha256"]}, "silesia")
xray_rows = []
with ExitStack() as active:
    pack = process(active,[public,"12"],"public-xray")
    env=dict(os.environ, MECHDEFLATE_LEVEL="12")
    for path, role in ((old12/"silesia-encoder", "F"),(old_peer,"libdeflate")):
        raw = subprocess.check_output([path, xray["input"], "--verify"],env=env)
        if role=="F":
            check_mech(raw,xray,12)
        else:
            assert {"bytes":len(raw),"sha256":digest(raw)} == expected12["silesia_independent_inflation"]["x-ray"][role]
            check_stream(raw,xray["data"])
    def open_thin(path,label):
        log = active.enter_context((out/f"{label}.stderr").open("wb"))
        proc = active.enter_context(subprocess.Popen([path,xray["input"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log, env=env))
        assert proc.stdout.readline() == b"READY\n"
        return proc
    thin = {"historical":open_thin(old12/"silesia-encoder","old-xray"), "historical_libdeflate":open_thin(old_peer,"old-libdeflate-xray")}
    schedule = [("public","historical","historical_libdeflate"), ("historical","public","historical_libdeflate"),
                ("historical_libdeflate","public","historical"), ("historical","historical_libdeflate","public"),
                ("public","historical_libdeflate","historical")]
    for i, order in enumerate(schedule):
        row={"warmup":i==0,"order":order}
        for role in order:
            if role=="public":
                row.update(public_call(pack,xray,12,i%2))
            else:
                row[role]=thin12_silesia_call(thin[role],xray,"F" if role=="historical" else "libdeflate")
        xray_rows.append(row)
    for proc in thin.values():
        send(proc,b"Q")
        assert proc.wait() == 0
    pack.stdin.close()
    assert pack.wait() == 0
    (out/"xray.json").write_text(json.dumps(xray_rows,indent=2)+"\n")
for level in (6,12):
    selected=[r for r in rows if r["level"]==level]
    medians={r["case"]:{a:median(v[a] for v in r["samples"]) for a in ("historical","public","public_libdeflate")} for r in selected}
    (out/f"level{level}.json").write_text(json.dumps(medians,indent=2)+"\n")
    print(level, len(medians), "public wins", sum(r["public"]<r["public_libdeflate"] for r in medians.values()))
    for name in ("empty","one-stored","320-overlap","prefix-natural-1024","prefix-natural-131072","prefix-natural-1048576","prefix-random-32769"):
        print(name, medians[name])
print("xray", xray_rows)
