"""Describe both codec inputs from the trusted source commit, before any package exists."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from support import blob, require, same, tree_hash

LIMITS = {"6":"17dbe09bf60651e4866286d7495060a707cfc83a5c3eb01815a0cce93802801d",
          "12":"ab75b415e1769823dfa35c162bc051dcf180357e66de1768e0bbadf710f32840"}


def describe(root, commit):
    def git(*args):
        return subprocess.check_output(["git","-C",root,*args])

    require(re.fullmatch("[0-9a-f]{40}",commit), "supply a full commit")
    same(git("rev-parse","HEAD").decode().strip(),commit,"independent checkout")
    same(git("status","--porcelain"),b"","clean source checkout")

    def source(name):
        return git("show",commit+":libraries/mechdeflate/"+name)

    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for name in ("assemble-level6.py","mechdeflate.mec","level6.mec"):
            (stage/name).write_bytes(source(name))
        assembled = subprocess.check_output([sys.executable,"-IB",stage/"assemble-level6.py"],cwd=stage)
    inputs = {}
    for level, code, cfg, limits in [
        ("6",assembled,"level6.mcfg","level6-native-compile-limits.json"),
        ("12",source("mechdeflate.mec"),"compiler.mcfg","native-compile-limits.json"),
    ]:
        text = source(cfg).decode("utf8")
        profiles = {}
        matches = re.findall(r'path:\s*"(profiles/[0-9a-f]{64}\.json)"\s*sha256:\s*"([0-9a-f]{64})"',text)
        same(len(matches),len(re.findall(r'\bpath:',text)), "unresolved profile")
        for name, digest in matches:
            same(blob(source(name)),digest,"profile "+name)
            profiles[name] = dict(sha256=digest,status="resolved")
        same(blob(source(limits)),LIMITS[level],"fixed limits "+level)
        inputs[level] = dict(source_sha256=blob(code), config_sha256=blob(source(cfg)),
                             limits_sha256=LIMITS[level], profiles=profiles)
    return {"commit":commit, "inputs":inputs,
            "pins":{level:tree_hash(row) for level,row in inputs.items()}}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("commit")
    args = p.parse_args()
    print(json.dumps(describe(args.root, args.commit), sort_keys=True, indent=2))
