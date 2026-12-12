import json
from pathlib import Path
import shlex
import subprocess
import sys


work = Path(sys.argv[1])
root = work.parent
source = root / "native-bit-extract-trial/source/libraries/mechdeflate"
config = Path(sys.argv[2])
output = Path(sys.argv[3])
output.mkdir()
dependencies = {}
for line in (work / "compiler.jsonl").read_text().splitlines():
    row = json.loads(line)
    if row.get("reason") == "compiler-artifact":
        for filename in row["filenames"]:
            if filename.endswith(".rlib"):
                dependencies[row["target"]["name"]] = filename
template = root / "level12-dense-prefetch-fused-literal/link.command"
arguments = shlex.split(template.read_text())
for index, arg in enumerate(arguments):
    name, sep, _ = arg.partition("=")
    if sep and name in dependencies:
        arguments[index] = f"{name}={dependencies[name]}"
helper = work / "inspect-checked"
arguments[arguments.index("-o") + 1] = str(helper)
with (work / "inspect-link.log").open("wb") as stream:
    subprocess.run(arguments, check=True, stdout=stream, stderr=subprocess.STDOUT)
with (output / "compile.log").open("wb") as stream:
    subprocess.run([helper, config, source / "mechdeflate.mec",
                    source / "native-compile-limits.json", output, "source"],
                   check=True, stdout=stream, stderr=subprocess.STDOUT)
