from pathlib import Path
import os, re, shlex, shutil, subprocess

root = Path(__file__).parent
trial = root / "checked-append-packet-spans"
out = trial / "prior-unlaid"
out.mkdir()
original = root / "checked-sliding-counts"
command = shlex.split((original / "level12.command").read_text())
command[0] = str(trial / "prior-capture/frontier")
command[-2] = str(out)
config = Path(command[1])
text = config.read_text()
shape = r'      \{\n        symbol: :mech_compact_numeric_3009_no_growth_composed\n        path: "profiles/069b98a9[^"\n]+"\n        sha256: [^\n]+\n      \}\n'
text, removed = re.subn(shape, "", text)
assert removed == 1
(out / "compiler.mcfg").write_text(text)
shutil.copytree(config.parent / "profiles", out / "profiles")
command[1] = str(out / "compiler.mcfg")
env = dict(os.environ, MECH_TRIAL_REGISTER_DUMP=str(out / "mech_compact_numeric_3009_no_growth_composed.vcode"))
(out / "command").write_text(shlex.join(command) + "\n")
with (out / "build.log").open("wb") as stream:
    subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT, check=True)
assert (original / "level12/program.mbc").read_bytes() == (out / "program.mbc").read_bytes()
