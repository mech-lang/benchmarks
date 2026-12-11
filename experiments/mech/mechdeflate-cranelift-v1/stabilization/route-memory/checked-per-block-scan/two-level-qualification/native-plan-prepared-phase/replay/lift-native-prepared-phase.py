
from pathlib import Path
import os
import shlex
import shutil
import subprocess
import sys
import time

root = Path(__file__).parent
prior = root / "native-source-query"
out = root / "native-source-phase"
out.mkdir()
tree = out / "gpu"
shutil.copytree(prior / "gpu/src", tree / "src")
p = tree / "src/native_artifact/program/compact/emit.rs"
code = p.read_text()
first = code.index("    if source_queries {\n        let primary =")
last = code.index("    let mut workers = Vec::new();", first)
p.write_text(code[:first] + """    if source_queries {
        // The ordinary, complete prepared phase, including its own seek,
        // lookahead, match recording and frequency updates.
        let phase = super::parallel::Entry::source_query(
            plan, "mech_probe_prepared_phase", 26128, 29869,
            vec![16401, 16838, 16839, 16840, 16405, 16406, 16408, 16410, 16411, 16831, 16413, 16457],
            16851,
        );
        return define_entry(module, prepared, observe, &shared, Some(&phase), &[], false, None);
    }
""" + code[last:])
p = tree / "src/native_artifact/program/compact/parallel.rs"
code = p.read_text()
assert code.count("        assert!(sites.len() < 1200);") == 1
p.write_text(code.replace("        assert!(sites.len() < 1200);", "        assert!(sites.len() < 4096);"))
args = shlex.split((prior / "gpu-ready.command").read_text())
args[-3] = str(tree / "src/lib.rs")
args[-1] = str(out / "libmech_gpu.rlib")
front = shlex.split((prior / "frontier-ready.command").read_text())
front = ["mech_gpu=" + args[-1] if arg.startswith("mech_gpu=") else arg for arg in front]
shutil.copytree(prior/"cli", out/"cli")
shutil.copy2(prior/"query.rs", out/"query.rs")
front[-3] = str(out/"query.rs")
front[-1] = str(out/"compiler")
native = shlex.split((prior / "source.command").read_text())
native[0] = front[-1]
native[-2] = str(out)
env = {**os.environ, "CARGO_PKG_VERSION":"0.3.5",
       "CARGO_MANIFEST_DIR":str(Path.cwd()/"hosts/gpu"), "MECH_INLINE_OWNER_RECORDS":"12"}
for name, cmd in [("gpu",args),("frontier",front),("source",native)]:
    (out/(name+".command")).write_text(shlex.join(cmd)+"\n")
    start = time.monotonic()
    with (out/(name+".log")).open("wb") as log:
        result = subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
    print(name, result.returncode, round(time.monotonic() - start, 2), flush=True)
    if result.returncode:
        print((out/(name+".log")).read_text()[-2600:])
        sys.exit(result.returncode)
