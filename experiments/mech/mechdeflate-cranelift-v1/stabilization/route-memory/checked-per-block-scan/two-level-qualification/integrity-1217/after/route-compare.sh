set -euo pipefail
cd "$JOB";umask 077;export PYTHONPATH="$RC"
dest=$1
mkdir "$dest"
shift
sha=("$1" "$2" "$RC"/panels/{measure.py,report.py} history/published-direct.csv review/boundaries.csv variants/route-compare.sh)
shasum -a 256 "${sha[@]}" >"$dest/inputs.sha256"
for tag in 1-before 2-after 3-after 4-before;do
  if [[ $tag == *before ]]; then bin=$1; else bin=$2;fi
  shasum -a 256 -c "$dest/inputs.sha256" >/dev/null
  casepath="$dest/$tag-sizes"
  python3 -B -m panels.measure "$bin" "$WORK/level6" history/published-direct.csv "$casepath" sizes 6 >"$casepath.log" 2>&1 || { tail -6 "$casepath.log" |cut -c1-152;exit 1; }
  python3 -B - "$casepath" <<'PY'
from pathlib import Path
import sys,csv
rows=lambda file: list(csv.DictReader(open(file)))
oracle={(r['name'],r['length']):r for r in rows('review/boundaries.csv')}
data=rows(Path(sys.argv[1])/'medians.csv')
if len(data)!=120 or len(oracle)!=120:raise ValueError('sizes')
misses=[]
for r in data:
 orig=oracle.pop((r['name'],r['bytes']))
 if (orig['input_hash'],orig['digest'])!=(r['input'],r['mech_sha']):misses.append(r['name']+'/'+r['bytes'])
if misses:raise ValueError('changed input or stream, retain and reject',misses)
print(sys.argv[1],'120/120 exact')
PY
  tail -2 "$casepath.log"
done
shasum -a 256 -c "$dest/inputs.sha256" >/dev/null
python3 -B -m panels.report "$dest" history/published-direct.csv "$dest/report.csv"
python3 -B review/wave.py "$dest" review/boundaries.csv "$dest"
