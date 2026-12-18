"""Use unmodified standard Cargo output for both the CLI and the JIT checks."""
import argparse
from pathlib import Path
import shutil
import subprocess
from types import SimpleNamespace
import checks
import compiler
from support import read, require, same, write

GUARD = "defer || (consider-fixed && (actual >= lower))"
MUTATIONS = {
    "absent-guard":"defer || (actual >= lower)",
    "disconnected-defer":"(consider-fixed && (actual >= lower)) || (consider-fixed && (actual == lower))",
}


def run(mech, build, output):
    output.mkdir()
    settings = SimpleNamespace(mech=mech,run=build)
    info = checks.cli(settings)
    write(output/"catalog.json",info)
    print("CLI and catalog",info["sha256"],info["catalog"],len(info["libraries"]),flush=True)
    artifacts = output/"probes"
    compiler.predicates(mech,build/"standard-artifacts.jsonl",artifacts)
    modules = sorted(artifacts.glob("*.diagnostic"))
    same(len(modules),10,"artifact count")
    for path in modules:
        report = read(path/"manifest.json")
        same(report["producer"]["compiler_sha256"],info["sha256"],"producer")
        same(report["backend"],"cranelift","backend")
    lib = mech/"libraries/mechdeflate"
    text = (lib/"mechdeflate.mec").read_text()
    same(text.count(GUARD),1,"shared guard")
    for name, replacement in MUTATIONS.items():
        stage = output/name
        stage.mkdir()
        shutil.copytree(lib/"profiles",stage/"profiles")
        shutil.copyfile(lib/"compiler.mcfg",stage/"compiler.mcfg")
        code = stage/"mechdeflate.mec"
        code.write_text(text.replace(GUARD,replacement))
        package = stage/"module"
        command = [mech/"target-closeout/release/mech","--no-config","build",code,"--backend",
                   "cranelift","--emit","compact-library","--compiler-config",stage/"compiler.mcfg",
                   "--native-compile-limits",lib/"native-compile-limits.json","--out",package]
        log = stage/"build.log"
        with log.open("xb") as f:
            result = subprocess.run(command,cwd=mech,stdout=f,stderr=subprocess.STDOUT,timeout=480)
        write(stage/"command.json",dict(argv=list(map(str,command)),exit=result.returncode))
        require(result.returncode>0 and b"requires whole-entry work and heap ownership" in log.read_bytes()
                and not list(stage.rglob("*.o")) and not list(stage.rglob("*.a")),name)
        print(name,"rejected before emission",flush=True)
    same(checks.cli(settings),info,"changed Cargo output")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("mech","build","output"):
        p.add_argument(name,type=Path)
    a = p.parse_args()
    run(a.mech.resolve(),a.build.resolve(),a.output.resolve())
