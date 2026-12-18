"""Attack the extracted records while leaving the outer archive untouched."""
from pathlib import Path
import json
import sys
from historical import ARM, ARCHIVE, check, extracted
from record_io import load, read, need


def test(root):
    base = root / ARM
    check(root)
    total = 0

    def reject(label, changes):
        nonlocal total
        original = {f: read(f) if f.exists() else None for f in changes}

        def apply(items):
            for f, data in items.items():
                if data is None:
                    f.unlink()
                else:
                    f.write_bytes(data)
        try:
            apply(changes)
            try:
                check(root)
            except ValueError as exc:
                print(label, "rejected", str(exc).split("/")[-1])
                total += 1
            else:
                raise ValueError("admitted " + label)
        finally:
            apply(original)

    def edit(data, **fields):
        return json.dumps({**data, **fields}).encode()

    streams = base / "streams"
    a, b = (streams/f"{i}.json" for i in (2,3))
    row = load(a)
    for field in ("source", "prefix"):
        wrong = {}
        for f in (a,b):
            r = load(f)
            stale = "0"*64
            wrong[f] = edit(r, **{field: stale}, raw=r["raw"].replace(r[field],stale))
        reject("echoed stale " + field, wrong)
    reject("one stale source", {a:edit(row, source="1"*64)})
    reject("wrong level", {a:edit(row, level=12)})
    reject("extra row field", {a:edit(row, sample=4)})
    reject("Boolean exit", {a:edit(row, code=False)})
    reject("duplicate key", {a:b'{"level":6,'+read(a)[1:]})
    reject("swapped pair", {a:read(b), b:read(a)})
    reject("missing pair", {a:None})
    reject("extra pair", {streams/"186.json":read(a)})
    reject("result length", {a:edit(row, raw=row["raw"].rstrip()+"1\n")})
    for f in streams.glob("[0-9]*.json"):
        r = load(f)
        m, c = r["raw"].splitlines(True)
        if m != c:
            reject("wrong actor", {f:edit(r, raw=c+m)})
            break
    else:
        raise ValueError("missing per-implementation negative test")
    d = base/"draw-12"
    f = d/"rows.csv"
    lines = read(f).splitlines(True)
    k = lines[101].split(b",")[4]
    need(len(k)==64 and lines[101].count(k)==2, "expected two hashes")
    for label, middle in {
        "two identical wrong outputs":[lines[101].replace(k,b"0"*64)],
        "missing":[],
        "duplicate":[lines[101]]*2,
        "reordered":[lines[102],lines[101]],
        "truncated":[lines[101][:-10]],
        "wrong input":[lines[101].replace(lines[101].split(b",")[3],b"0"*64)],
        "extra field":[lines[101].rstrip()+b",1\n"],
    }.items():
        skip = 103 if label == "reordered" else 102
        reject(label, {f:b"".join(lines[:101]+middle+lines[skip:])})
    reject("extra row", {f:read(f)+lines[-1]})
    spec = d/"spec.json"
    draw = d/"draw.json"
    reject("wrong worker", {spec:edit(load(spec), workers={})})
    reject("wrong run", {draw:edit(load(draw), seed="0"*48)})
    reject("wrong aggregate", {d/"candidate.json":b'{"exit":0}'})
    check(root)
    need(total == 23, "missing rejection tests")
    print(total, "inner mutations rejected. Restored replay passed.")


if __name__ == "__main__":
    with extracted(Path(sys.argv[1]) if len(sys.argv)>1 else ARCHIVE) as tree:
        test(tree)
