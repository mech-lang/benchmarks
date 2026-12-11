set -euo pipefail
candidate=$1
published=$2
reference=$3
verify=$4
out=$5
mkdir "$out"
test -f "$candidate/finished"
pkg="$candidate/relocated/mechdeflate"
archive="$pkg/lib/libmechdeflate.a"
shasum -a 256 -c "$candidate/archive.sha256"
cmp "$published/build/program.o" "$pkg/build/program.o"
cmp "$published/levels/6/program.o" "$pkg/levels/6/program.o"
nm -u "$pkg/levels/6/program.o" > "$out/level6-imports.txt"
for symbol in with_prepared_matches apply_prepared_matches pin_prepared_matches; do
    rg -q "_mech_compact_$symbol$" "$out/level6-imports.txt"
done
shasum -a 256 "$pkg/build/program.o" "$pkg/levels/6/program.o" > "$out/objects.sha256"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" "$verify" "$archive" \
  -liconv -lresolv -pthread -o "$out/verify" 2>"$out/link.stderr"
cd "$out"
./verify "$reference/silesia/x-ray" "$reference/silesia/xml"
python3 -B - "$reference" <<'PY' | tee checks.stdout
from hashlib import sha256
import json
from pathlib import Path
import sys
import zlib

reference = Path(sys.argv[1])
expected = json.loads((reference / "level6/verified.json").read_text())["silesia"]
for name, file in [("x-ray", "large-one.deflate"), ("xml", "large-two.deflate"), ("xml", "tight-budget.deflate")]:
    stream = Path(file).read_bytes()
    checksum = sha256(stream).hexdigest()
    assert {"bytes": len(stream), "sha256": checksum} == expected[name]["mech"]
    decoder = zlib.decompressobj(-15)
    assert decoder.decompress(stream) + decoder.flush() == (reference / "silesia" / name).read_bytes()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    print(f"{name} {file} {len(stream)} {checksum}")
PY
