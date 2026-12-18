"""Additional *inner* checks for the original December 17 parity evidence."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import tarfile

from record_io import inventory, load, need, read, same, table

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "parity" / "observations.tar.gz"
PARITY = "b69046e1825b7e527ed5ad82d583d613d5c353d899ed7904afcbd9b60a3d082a"
PUBLISHED = "58aacf08a0005d18895c5a5e5efde2f1ec29949696b2342a3af07a49357584fe"
GENERATED = "90fa4d62e4ef32123fdde4e1f4a0d2de31c89f491da5d7344da82521bd38f986"
ARM = Path("equality/kraftfloor2mapped")
# The old receipt does not record per-call capacities or generated output sizes.
# The independently rerun reference covers the whole length-framed response.
PINS = {
    "before.sha": "1fb4679c3ed48fc307988b8baa789b12845cd0044dbc486ec1ee194322e198e6",
    "after.sha": "b26430bf16cd2ca967de2b41ef98cbd85b1024a9bf481ad2b992031ad3e177df",
    "combined/manifest.json": "3ea175bfd4a1bf3a9ecd45bf4910edd15b466382d39ad004543ec3bb5adf7dee",
    "streams/binding.json": "23821bb68ea15e9b52928b75cffa7134fe886ed2c4be4dad444465f87d83d0f5",
    "draw-6/spec.json": "f03246cc6c1719a196da77d01f6ccf822a8fe41c743c3625190f9e02dc7faad9",
    "draw-12/spec.json": "ec06f91a366f94dd548341581d67d2e0ca10fd4fc5e50beaf2b9cb6804afce6f",
    "draw-6/draw.json": "fbbab938cd3d488a6e4d148ff392cdd43bcdb28ad5282bb9593081d2f1d9c922",
    "draw-12/draw.json": "81963a9aa8b0f97e08bb5ee2c42578e3db51bfa29b1f7c9640fb0e2a807b0c8c",
}
RESPONSES = {
    "6": "183e62f28401eb0e648bc89b5e8240009ca5fafc3759cbd9bf190ab2e4b6bc76",
    "12": "ba9e4a0c7f2f725a0d669d66eaf6410ba0f0cfae5f48c220cefd2dc0a10c451e",
}


def check(root):
    base = root / ARM
    for name, pin in PINS.items():
        read(base/name, pin)
    read(root/"variants/stream-qualification.py",
         "1abdb9ac6c8f92690562fb70fa4c80eb093ea408b5525dcb67d360a2f1f81d23")
    pub = table(HERE/"published.csv", PUBLISHED)
    need(len(pub) == len({(r['level'],r['group'],r['case']) for r in pub}) == 186, "coverage")
    directory = base / "streams"
    inventory(directory, ["binding.json", *(f"{i}.json" for i in range(186))])
    for i, r in enumerate(pub):
        raw = "".join(" ".join((r[actor+"_sha"],r["source"],r["prefix"],
                                r[actor+"_bytes"]))+"\n" for actor in ("mech", "c"))
        expected = dict(case=r['case'], level=int(r['level']), suite=r['group'],
                        source=r['source'], prefix=r['prefix'], code=0, raw=raw, stderr="")
        same(load(directory/f"{i}.json"), expected, f"published pair {i}")
    generated = table(HERE/"generated.csv", GENERATED)
    need(len(generated) == 830, "draw coverage")
    for level, response in RESPONSES.items():
        d = base / ("draw-"+level)
        inventory(d, ("draw.json", "spec.json", "rows.csv", "baseline.json", "candidate.json",
                      "baseline.stderr", "candidate.stderr"))
        for actor in ("baseline", "candidate"):
            same(load(d/(actor+".json")), {"exit": 0, "sha256": response}, actor)
            need(not read(d/(actor+".stderr")), "worker error")
        rows = table(d/"rows.csv")
        refs = [r for r in generated if r['level'] == level]
        need(len(rows) == len(refs) == 415, "draw count")
        for i, (row, ref) in enumerate(zip(rows,refs,strict=True)):
            need(ref["index"] == str(i), "draw order")
            expected = dict(case=str(i), kind=ref["kind"], length=ref["length"],
                            input=ref["input"], before=ref["expected_body"], after=ref["expected_body"],
                            valid_before="True", valid_after="True", equal="True")
            same(row, expected, f"generated {level}/{i}")


@contextmanager
def extracted(archive):
    import io
    with TemporaryDirectory() as d, tarfile.open(fileobj=io.BytesIO(read(archive, PARITY))) as tar:
        members = tar.getmembers()
        need(all(m.isfile() for m in members) and
             len({m.name for m in members}) == len(members), "archive layout")
        tar.extractall(d, filter="data")
        yield Path(d)


if __name__ == "__main__":
    import sys
    with extracted(Path(sys.argv[1]) if len(sys.argv)>1 else ARCHIVE) as root:
        check(root)
        print("Independent inner replay passed for 186 published pairs and 830 generated pairs")
