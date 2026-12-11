set -euo pipefail
s=$(dirname "$0")
r=$1
p=$2
l=$3
out=$4
level=$5
obj=$6
mkdir -p "$out"
if [ "$level" = 6 ]; then
  pkg="$r/production-builds/level6"
  lib="$pkg/lib/libmechdeflate_level6.a"
  includes=(-I"$s" -I"$pkg/include")
  sym=mech_compact_mechdeflate_level6_v2
else
  pkg="$r/relocated/mechdeflate"
  lib="$pkg/lib/libmechdeflate.a"
  includes=(-I"$pkg/include")
  sym=mech_compact_mechdeflate_v2
fi
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$p" "${includes[@]}" "$s/one-cpu.c" "$p/fixture-public-abi.c" "$obj" "$l/encoder.o" "$l/libdeflate-alloc.o" "$l/libdeflate-arm.o" "$lib" -liconv -lresolv "-Wl,-map,$out/link.map" -o "$out/direct"
python3 - "$out/link.map" "$sym" "$obj" <<'PY'
import re,sys
from pathlib import Path
lines=Path(sys.argv[1]).read_text(errors='replace').splitlines()
needle=sys.argv[2]
obj=sys.argv[3]
id,=[re.search(r'\[\s*(\d+)\]',line)[1] for line in lines if line.endswith(' '+obj)]
lines=[l for l in lines if l.endswith(' _'+needle) or l.endswith('\t_'+needle)]
assert len(lines)==1 and re.search(r'\[\s*(\d+)\]',lines[0])[1]==id,lines
print(lines[0],id)
PY
shasum -a 256 "$obj" "$out/direct" > "$out/identities.sha256"
