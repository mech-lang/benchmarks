
set -euo pipefail
s=$1
data=$2
release=$3
build=$s/scoped-history-probe
stable=$s/byte-work/package
runtime=$s/runtime-carry
out=$s/scoped-public-tests
mkdir "$out"
cd "$out"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$stable/include" "$s/verify-scoped-public.c" \
    "$build/level12/diagnostic.o" "$build/level6/diagnostic.o" "$runtime/allocator.o" "$runtime/runtime-history.a" \
    -liconv -lresolv -pthread "-Wl,-alias,_mech_compact_mechdeflate_level6_v2,_mech_compact_mechdeflate_l6_v2" \
    "-Wl,-map,$out/consumer.map" -o verify 2>link.log
./verify "$data/x-ray" "$data/xml"
python3 -B - "$release/level6-full/verified.json" "$data" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys
import zlib

expected, data = map(Path,sys.argv[1:])
streams = json.loads(expected.read_bytes())['silesia']
for name,file in [('x-ray','large-one.deflate'),('xml','large-two.deflate'),('xml','tight-budget.deflate')]:
    stream=Path(file).read_bytes()
    h=dict(bytes=len(stream),sha256=sha256(stream).hexdigest())
    assert h==streams[name]['mech'], (name,file,h,streams[name])
    assert zlib.decompress(stream,-15)==(data/name).read_bytes()
    print(name,file,h['bytes'],h['sha256'])
PY
