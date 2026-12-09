#!/usr/bin/env bash
set -euo pipefail
recipe=$(cd "$(dirname "$0")" && pwd)
package=$(cd "${1:?path to the relocated two-level package}" && pwd)
want=${2:?frozen archive SHA-256}
out=${3:?new driver output directory}
mkdir "$out"
out=$(cd "$out" && pwd)
archive="$package/lib/libmechdeflate.a"
verify_archive() {
    test "$(shasum -a 256 "$archive" | cut -d ' ' -f 1)" = "$want"
}
verify_archive
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$package/include" \
  -c "$recipe/fixture-public-abi.c" -o "$out/fixture-public-abi.o"
cc -O2 -Wall -Wextra -Werror -I"$package/include" "$recipe/fixture-public-worker.m" \
  "$out/fixture-public-abi.o" "$archive" -framework Foundation -lz -liconv -lresolv \
  "-Wl,-map,$out/fixture-link-map.txt" -o "$out/fixture-worker"
verify_archive
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$package/include" "$recipe/silesia-public.c" \
  "$archive" -liconv -lresolv "-Wl,-map,$out/silesia-link-map.txt" -o "$out/silesia-worker"
verify_archive
shasum -a 256 "$archive" "$out/fixture-worker" "$out/silesia-worker" > "$out/linked-inputs.sha256"

cc -std=c11 -O2 -Wall -Wextra -Werror -I"$package/include" \
  "$recipe/level6-public-actor.c" "$out/fixture-public-abi.o" "$archive" \
  -liconv -lresolv "-Wl,-map,$out/level6-link-map.txt" -o "$out/level6-actor"
verify_archive
python3 - "$want" "$archive" "$out/level6-actor" "$out/level6-link-map.txt" > "$out/level6-binding.json" <<'PY_BINDING'
import hashlib
import json
from pathlib import Path
import sys

files = {}
for name, argument in zip(("archive", "actor", "link_map"), sys.argv[2:], strict=True):
    path = Path(argument)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    files[name] = {"path": str(path), "sha256": digest}
if files["archive"]["sha256"] != sys.argv[1]:
    raise SystemExit("Archive digest changed after linking the Level 6 actor")
print(json.dumps(files, indent=2))
PY_BINDING
