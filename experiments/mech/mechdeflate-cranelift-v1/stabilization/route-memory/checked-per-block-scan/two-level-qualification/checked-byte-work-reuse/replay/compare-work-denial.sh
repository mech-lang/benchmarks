
set -euo pipefail
s=$1
stage=$2
prior=$3
candidate=$4
mkdir "$stage"
for role in prior candidate; do
  if [ "$role" = prior ]; then pkg=$prior; else pkg=$candidate; fi
  cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" "$s/work-denied-latency.c" "$pkg/lib/libmechdeflate.a" -liconv -lresolv "-Wl,-map,$stage/$role.map" -o "$stage/$role" 2>"$stage/$role.link"
done
for order in 'prior candidate' 'candidate prior'; do
  if [ "$order" = 'prior candidate' ]; then leg=forward; else leg=reverse; fi
  for k in $order; do
    for level in 6 12; do
      "$stage/$k" "$level" > "$stage/$leg-$k-$level.tsv"
    done
  done
done
python3 -B - "$stage" <<'PY'
import json,statistics,sys
from pathlib import Path
p=Path(sys.argv[1])
d={}
for order in ['forward','reverse']:
    for level in [6,12]:
        key=f'{order}-{level}'
        d[key]={}
        for kind in ['prior','candidate']:
            f=p/f'{order}-{kind}-{level}.tsv'
            lines=[list(map(int,row.split())) for row in f.read_text().splitlines()]
            assert len(lines)==64 and [row[0] for row in lines]==list(range(64))
            d[key][kind]=dict(
                changed_median_ns=statistics.median(row[1] for row in lines[1:]),
                reused_median_ns=statistics.median(row[2] for row in lines),
                samples=len(lines))
(p/'results.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d))
PY
