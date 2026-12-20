"""Link checked compact-library objects to an independently compiled runtime.

This is a diagnostic link, not a release package. Use an uninstrumented
runtime built with the canonical native program runtime feature and the
package builder's MECH_INLINE_OWNER_RECORDS=12. The output receipt is for
the equal-setup consumer only. All code is emitted by the normal compiler.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def link(compiler, checked, host, allocator, out):
    inputs = [host/"libhost.a", allocator, checked/"program.o", checked/"entry_6.o"]
    hashes = {f.name:digest(f) for f in [*inputs, checked/"lib.rs", host/"libmech_gpu.rlib"]}
    out.mkdir()
    (out/"lib").mkdir()
    (out/"include").mkdir()
    archive = out/"lib/libmechdeflate.a"
    header = out/"include/mechdeflate.h"
    shutil.copyfile(checked/header.name, header)
    subprocess.run(["libtool","-static","-o",archive,*inputs],check=True)
    if any(hashes[p.name] != digest(p) for p in inputs):
        raise ValueError("link inputs changed")
    receipt = dict(schema="diagnostic-independent-runtime-link-v1", compiler_sha256=digest(compiler),
                   inputs=hashes, archive_sha256=digest(archive),
                   files_sha256={str(p.relative_to(out)):digest(p) for p in [archive,header]})
    (out/"manifest.json").write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")


if __name__ == "__main__":
    link(*map(Path,sys.argv[1:]))
