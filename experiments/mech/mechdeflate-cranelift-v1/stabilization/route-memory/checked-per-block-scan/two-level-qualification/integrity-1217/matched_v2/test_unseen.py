"""Exercise independent workers with public test seeds. No scoring or secret draw."""
from pathlib import Path
import tempfile
from argparse import Namespace
from unseen import book, holdout, sha, canonical, read, need, run, seal
from test_holdout import reject

def rehearse(tmp,a,r,pin_a,pin_r):
    testfile=tmp/"files"
    testfile.mkdir()
    (testfile/"artificial").write_bytes(bytes(range(256))*4102)
    plan=tmp/"dry-run"
    wa=book(a,pin_a)
    workers=dict(A=wa,B=wa,R=book(r,pin_r))
    plan.write_text(canonical(dict(protocol=seal.PROTOCOL,workers=workers,
                programs=seal.programs(),generator=holdout.generator(),archive=wa["archive"],
                policy=seal.policy(),mech="a"*40,bench="b"*40,command_plan=sha(b"test"),
                cli=sha(b"cli"),machine="test",python="test",peer_inputs=seal.BRIEF_PINS)))
    pin=sha(read(plan))
    data=seal.verify(plan,pin)
    for field in data:
        corrupt=tmp/"incomplete"
        corrupt.write_text(canonical({k:v for k,v in data.items() if k!=field}))
        reject(lambda:seal.verify(corrupt,sha(read(corrupt))))
    seeds={k:sha(k.encode()) for k in ("draw6","draw12","extras")}
    seeds["contrast"]=[sha(str(i).encode()) for i in range(17)]
    spec=holdout.derive(testfile,pin,seeds)
    manifest=tmp/"review"
    manifest.write_text(canonical(spec))
    args=Namespace(freeze=plan,freeze_pin=pin,review=manifest,review_pin=sha(read(manifest)),
                   r=r,a=a,b=a,ref=tmp/"ref",folder=tmp/"runs",files=testfile)
    for step in ("reference","plan","before"):
        args.action=step
        run(args)
        print(step,"ok",flush=True)
    args.action="streams"
    args.side="before"
    path=args.folder/"before"/"B-mech"/"0.raw"
    raw=read(path)
    path.write_bytes(raw[:-1])
    reject(lambda:run(args))
    path.write_bytes(raw)
    run(args)
    print("independent challenge replay and truncation control passed")


if __name__=="__main__":
    import sys
    a,r,pa,pr=sys.argv[1:]
    with tempfile.TemporaryDirectory() as d:
        rehearse(Path(d),Path(a),Path(r),pa,pr)
