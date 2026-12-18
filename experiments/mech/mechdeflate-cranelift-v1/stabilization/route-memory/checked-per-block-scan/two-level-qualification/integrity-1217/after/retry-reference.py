from pathlib import Path
from support import read,checked,sha,write
import shutil,os,subprocess
os.environ.update(CARGO_BUILD_JOBS='1',CARGO_NET_OFFLINE='true',RUSTUP_TOOLCHAIN='nightly-2026-03-03')
p=Path('parser-libraries/reference')
old=read(p/'input.json')
for f,h in old['inputs'].items():checked(Path(f),h)
cmd=old['argv'][:]
source=Path(cmd[3])
key=source.with_name("mechdeflate_l6.mec")
assert not key.exists()
shutil.copyfile(source,key)
assert sha(key)==sha(source)
cmd[3]=str(key)
cmd[-1]=str((p/'module-2').resolve())
write(p/'input-2.json',dict(argv=cmd,inputs={**old['inputs'],str(key):sha(key)}))
with (p/'build-2.log').open('xb') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
