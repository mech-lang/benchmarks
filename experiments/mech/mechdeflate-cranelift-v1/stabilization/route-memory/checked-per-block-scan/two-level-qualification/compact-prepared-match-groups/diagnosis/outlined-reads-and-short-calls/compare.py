from pathlib import Path
from hashlib import sha256
from statistics import median
import json
import subprocess
import sys
import zlib

release, ref, base, new, out = map(Path, sys.argv[1:6])
level = int(sys.argv[6])
assert level in (6, 12)
requested = set(sys.argv[7:])

def read(path):
    return json.loads(path.read_bytes())

def digest(data):
    return sha256(data).hexdigest()

def verify(raw, source):
    inflater = zlib.decompressobj(-15)
    assert inflater.decompress(raw) + inflater.flush() == source
    assert inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail
    return dict(bytes=len(raw), sha256=digest(raw))

fixtures = read(ref/"level12-fixture-stage/fixtures.json")
expect6 = read(release/"level6-full/verified.json")
expect12 = read(ref/"level12-reference.json")["silesia_independent_inflation"]
files = read(ref/"silesia/corpus.json")["files"]
silesia = [dict(name=n, input=ref/"silesia"/n, prefix=release/"level6-full/empty-prefix",
                capacity=0, input_sha256=h["sha256"]) for n,h in files.items()]
out.mkdir()
result = dict(level=level, actors=dict(archive=digest(base.read_bytes()), candidate=digest(new.read_bytes())),
              suites={})

with subprocess.Popen([base, str(level)], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as old, \
     subprocess.Popen([new, str(level)], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as candidate:
    actors = {"archive": old, "candidate": candidate}
    for suite, entries in (("fixtures", fixtures), ("silesia", silesia)):
        rows = {}
        for i, case in enumerate(entries):
            name = case["name"]
            if requested and suite not in requested and name not in requested:
                continue
            x = Path(case["input"]).read_bytes()
            p = Path(case["prefix"]).read_bytes()
            assert digest(x) == case["input_sha256"]
            samples = []
            for rep in range(1 + (4 if name == "x-ray" else 2)):
                first = (i + rep) % 2
                order = ("archive", "candidate") if (first == 1) else ("candidate", "archive")
                sample = {"warmup": rep == 0, "order": order, "runs": {}}
                for label in order:
                    child = actors[label]
                    child.stdin.write(f"{case['input']} {case['prefix']} {case['capacity']} {first}\n".encode())
                    child.stdin.flush()
                    fields = child.stdout.readline()
                    mt, ct, ml, cl, mc, cc = map(int, fields.split())
                    m = child.stdout.read(ml)
                    c = child.stdout.read(cl)
                    assert len(m)==ml and len(c)==cl and m.startswith(p) and c.startswith(p)
                    m_out, c_out = verify(m[len(p):], x), verify(c[len(p):], x)
                    if level == 6:
                        assert m_out == expect6[suite][name]["mech"], (label, name, m_out)
                        assert c_out == expect6[suite][name]["libdeflate"], (label, name, c_out)
                    elif suite == "silesia":
                        assert m_out == expect12[name]["F"] and c_out == expect12[name]["libdeflate"], (label, name, m_out)
                    else:
                        assert m == Path(case["expected"]).read_bytes(), (label, name, m_out)
                    sample["runs"][label] = dict(mech=dict(ns=mt, cpu_ns=mc, **m_out),
                                                  libdeflate=dict(ns=ct, cpu_ns=cc, **c_out),
                                                  first="libdeflate" if first else "mech")
                samples.append(sample)
            row = {}
            for label in actors:
                med = {who: median(sample["runs"][label][who]["ns"] for sample in samples[1:])
                       for who in ("mech", "libdeflate")}
                row[label] = dict(median_ns=med, mech_over_libdeflate=med["mech"]/med["libdeflate"])
            row["candidate_over_archive"] = row["candidate"]["median_ns"]["mech"]/row["archive"]["median_ns"]["mech"]
            row["samples"] = samples
            rows[name] = row

        if rows:
            summary = {}
            for label in actors:
                totals = {who: sum(row[label]["median_ns"][who] for row in rows.values())
                          for who in ("mech", "libdeflate")}
                wins = sum(row[label]["mech_over_libdeflate"] < 1 for row in rows.values())
                summary[label] = dict(count=len(rows), wins=wins, totals_ns=totals)
            print(level, suite, summary, flush=True)
            result["suites"][suite] = dict(summary=summary, rows=rows)
            (out/"observations.json").write_text(json.dumps(result,indent=2)+"\n")
    for child in actors.values():
        child.stdin.close()
        assert child.wait() == 0
