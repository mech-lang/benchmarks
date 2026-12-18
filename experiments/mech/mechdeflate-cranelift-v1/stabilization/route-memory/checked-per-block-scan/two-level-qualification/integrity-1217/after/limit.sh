set -eu;umask 077;cd "$JOB"
out="$1"; mkdir "$out"
python3 -B - "$M0/libraries/mechdeflate/tests/production-consumer.c" <<'PYTHON'
import sys
from pathlib import Path
txt=Path(sys.argv[1]).read_text().rstrip()
assert txt.endswith('}')
Path('variants/consumer-with-return.h').write_text(txt[:-1]+'    return 0;\n}\n')
PYTHON
level_budget=$(awk '/^level 12, 200003 input bytes, work boundary /{print $NF}' devchecks/production-consumer.log)
test -n "$level_budget"
printf '%s\n' "$level_budget" >"$out/ceiling.txt"
for entry in baseline rounded exact tree;do
 case "$entry" in
  baseline) body=dev-unchanged/build/program.o;;
  rounded) body=reserve-lib/build/program.o;;
  exact) body=direct-lib/build/program.o;;
  tree) body=safety-tree/tree.o;;
 esac
 cc -std=c11 -O2 -Wall -Wextra -Werror -Idev-unchanged/include -I"$M0/libraries/mechdeflate/tests" variants/limit.c "$body" dev-unchanged/levels/6/program.o dev-unchanged/lib/libmechdeflate.a -liconv -lresolv -lz -pthread -o "$out/$entry" >"$out/$entry.build.log" 2>&1 || { tail -8 "$out/$entry.build.log" |cut -c1-134;exit 1; }
 shasum -a 256 "$out/$entry" "$body" dev-unchanged/levels/6/program.o dev-unchanged/lib/libmechdeflate.a "$M0/libraries/mechdeflate/tests/production-consumer.c" variants/consumer-with-return.h variants/limit.c >"$out/$entry.sha"
 "$out/$entry" "$level_budget" >"$out/$entry.log"
 echo "$entry $(cat "$out/$entry.log")"
done
