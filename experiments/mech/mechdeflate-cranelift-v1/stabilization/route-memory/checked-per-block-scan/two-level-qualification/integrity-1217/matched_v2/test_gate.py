"""Synthetic development gate and length probes. No timings."""
from pathlib import Path
from tempfile import TemporaryDirectory
from report import gate, POLICIES, measures
from protocol import parse, ROTATION
from datasets import describe
from record_io import need, same, sha


def screen():
    rows=[dict(level=lv,study=s,case=str(i),policy=p,panel="main",B_ratio=0.9)
          for lv in (6,12) for s,n in (("fixtures",81),("silesia",12))
          for p in POLICIES for i in range(n)]
    def check(data,expected):
        with TemporaryDirectory() as root:
            gate(Path(root),data)
            same((Path(root)/"verdict.txt").read_text().strip(),expected,"verdict")
    check(rows,"PASS")
    for p in POLICIES:
        row=next(r for r in rows if r["policy"]==p)
        row["B_ratio"]=1.01
        check(rows,"FAIL")
        row["B_ratio"]=0.9
    try:
        check(rows[:-1],"PASS")
    except ValueError as exc:
        need("incomplete" in str(exc),"wrong rejection")
        return
    raise ValueError("accepted missing case")


def probe():
    m=describe(6,"tests","fixtures","tiny",b"x",b"",0)
    m["mech"]=m["c"]=[6,"a"*64]
    stamp=f"case 0 6 0 4 1 0 0 6 {sha(b'x')} {sha(b'')}"
    lines=["run pin paired",stamp]
    lines.extend(f"pre {k} 6 6 "+m["c"][1] for k in range(4))
    lines.extend(f"batch {r} {j} {(x+r)%4} 512 3072 512 0 2"
                 for r in range(4) for j,x in enumerate(ROTATION))
    lines.extend(f"short {k} 5 5 "+'b'*64 for k in range(4))
    for r in range(4):
        for j in range(4):
            for z in range(2):
                alt=(r+z)%2
                lines.append(f"length {r} {(j+r)%4} {alt} 2816 {512*(1+alt)} 1 2")
    lines.extend(f"post {k} 6 6 "+m["c"][1] for k in range(4))
    lines.append(stamp)
    def decode(data):
        raw=("\n".join(data)+"\n").encode()
        return [b for _,_,b in parse(raw,"pin","paired",[m],[dict(index=0,offset=0,rounds=4)],0)]
    blocks=decode(lines)
    for p in POLICIES:
        result=measures([blocks,blocks],p,[p])
        same(result["mech_change_ratio"],2.0,"ratio")
        same(result["c_threads_after_max"],2,"threads")
    del lines[26]
    try:
        decode(lines)
    except ValueError:
        return
    raise ValueError("accepted missing probe")


if __name__=="__main__":
    screen()
    probe()
