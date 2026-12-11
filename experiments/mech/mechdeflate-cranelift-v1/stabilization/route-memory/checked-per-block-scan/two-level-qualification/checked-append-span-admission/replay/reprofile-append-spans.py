from pathlib import Path
import os, re, shlex, shutil, subprocess, sys

root = Path(__file__).parent
dev = Path.cwd()
trial = root / os.environ.get("MECH_APPEND_TRIAL", "checked-append-packet-spans")
out = trial / sys.argv[1]
out.mkdir()
symbol = "mech_compact_numeric_3009_no_growth_composed"
frontier = shlex.split((trial / "frontier.command").read_text())
original = Path(frontier[-3])
patched = trial / "inspect"
if not patched.exists():
    patched.mkdir()
    shutil.copyfile(original, patched / "frontier.rs")
    shutil.copytree(original.parent / "cli", patched / "cli")
    config = patched / "cli/command/config.rs"
    source = config.read_text()
    old = "        let compiler = NativeCompilerConfiguration::capture("
    assert source.count(old) == 1
    config.write_text(source.replace(old, """        let mut legacy = legacy;
        if let Some(path) = std::env::var_os("MECH_TRIAL_REGISTER_DUMP") {
            legacy.insert("MECH_INSPECT_PHASE_REGISTER_PROFILE".into(), path.to_string_lossy().into());
        }
""" + old))
    frontier[-3] = str(patched / "frontier.rs")
    frontier[-1] = str(patched / "frontier")
    (patched / "build.command").write_text(shlex.join(frontier) + "\n")
    with (patched / "build.log").open("wb") as output:
        subprocess.run(frontier, stdout=output, stderr=subprocess.STDOUT, check=True)

recipes = dev / "libraries/mechdeflate"
cfg = (recipes / "compiler.mcfg").read_text()
matcher = re.compile(r"      \{\n        symbol: :" + symbol + r"\n        path: [^\n]+\n        sha256: [^\n]+\n      \}\n")
bindings = list(matcher.finditer(cfg))
assert len(bindings) == 2
profile = Path(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "-" else None
layout = Path(sys.argv[3]) if len(sys.argv) > 3 else None
import hashlib
(out / "profiles").mkdir()
for path in (recipes / "profiles").glob("*.json"):
    shutil.copyfile(path, out / "profiles" / path.name)

def wire(match, replacement):
    if replacement is None:
        return ""
    contents = replacement.read_bytes()
    sha = hashlib.sha256(contents).hexdigest()
    (out / "profiles" / (sha + ".json")).write_bytes(contents)
    return re.sub(r"[0-9a-f]{64}", sha, match.group())

active = iter((layout, profile))
cfg = matcher.sub(lambda match: wire(match, next(active)), cfg)
(out / "compiler.mcfg").write_text(cfg)
command = shlex.split((root / "scoped-history-probe/level12.command").read_text())
command[0] = str(patched / "frontier")
command[1] = str(out / "compiler.mcfg")
command[-2] = str(out)
if len(sys.argv) > 4:
    command[-1] = sys.argv[4]
(out / "command").write_text(shlex.join(command) + "\n")
env = dict(os.environ)
if layout is None:
    env["MECH_TRIAL_REGISTER_DUMP"] = str(out / (symbol + ".vcode"))
with (out / "build.log").open("wb") as stream:
    run = subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT)
if run.returncode:
    print((out / "build.log").read_text()[-4600:])
sys.exit(run.returncode)
