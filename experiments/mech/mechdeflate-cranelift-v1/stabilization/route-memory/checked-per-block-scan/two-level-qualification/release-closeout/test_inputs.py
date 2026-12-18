"""Tamper with *both* package copies, referenced files and both local sources."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
from types import SimpleNamespace

import checks
from support import blob, read, require, same, sha


def exercise(mech, pkg, cli, temp):
    stage = temp / "libraries/mechdeflate"
    stage.mkdir(parents=True)
    source = mech / "libraries/mechdeflate"
    assembled = subprocess.check_output([sys.executable, "-B", source/"assemble-level6.py"])
    (temp/"mechdeflate_level6.mec").write_bytes(assembled)
    original = (source/"mechdeflate.mec").read_bytes()
    (stage/"mechdeflate.mec").write_bytes(original)
    manifest = read(pkg/"manifest.json")
    dest = temp / "pkg"
    replica = temp / "copy"
    for folder in (dest,replica):
        shutil.copytree(pkg,folder)
    params = SimpleNamespace(mech=temp,run=temp,package=dest,relocated=replica)
    build = {"sha256":sha(cli)}

    def bundle():
        with tarfile.open(temp/"mechdeflate.tar.gz", "w:gz", compresslevel=0) as tar:
            tar.add(dest, arcname="mechdeflate")

    bundle()
    print("Accepted control", checks.package(params,build)["archive"], flush=True)
    rejected = set()
    for level in ("6","12"):
        prefix = "levels/6/" if level=="6" else ""
        for key, path in [
            ("source_sha256", "levels/6/source.mec" if prefix else "source/mechdeflate.mec"),
            ("config_sha256",prefix+"compiler.mcfg"),
            ("limits_sha256",prefix+"native-compile-limits.json"),
            ("profiles",next(iter(manifest["levels"]["12"]["inputs"]["profiles"]))),
        ]:
            m = deepcopy(manifest)
            inputs = m["levels"][level]["inputs"]
            data = (pkg/path).read_bytes()
            changed = data + b" "
            if key == "profiles":
                if level == "6":
                    # This level has no profiles. Inject an otherwise valid, already packaged one.
                    changed = data
                inputs[key][path] = dict(sha256=blob(changed),status="resolved")
                if level == "12":
                    m["profiles"] = inputs[key]
            else:
                inputs[key] = blob(changed)
            m["files_sha256"][path] = blob(changed)
            if key == "source_sha256":
                (temp/"mechdeflate_level6.mec" if prefix else stage/"mechdeflate.mec").write_bytes(changed)
            for folder in (dest,replica):
                (folder/path).write_bytes(changed)
                (folder/"manifest.json").write_text(json.dumps(m))
            bundle()
            try:
                checks.package(params,build)
            except ValueError as e:
                require(("Level "+level) in str(e), f"unrelated rejection {e}")
                rejected.add((level,key))
                print("Rejected coherent edit",level,key,flush=True)
            else:
                raise ValueError("admitted "+level+" "+key)
            for folder in (dest,replica):
                (folder/path).write_bytes(data)
                shutil.copyfile(pkg/"manifest.json",folder/"manifest.json")
            (temp/"mechdeflate_level6.mec").write_bytes(assembled)
            (stage/"mechdeflate.mec").write_bytes(original)
    same(len(rejected),8,"negative controls")
    bundle()
    print("Accepted restored control",checks.package(params,build)["archive"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("mech","package","cli"):
        p.add_argument(name,type=Path)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        exercise(a.mech,a.package,a.cli,Path(d))
