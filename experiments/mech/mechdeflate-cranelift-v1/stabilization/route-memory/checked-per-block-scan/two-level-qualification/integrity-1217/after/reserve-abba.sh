set -euo pipefail
ulimit -c 0
umask 077
export PYTHONPATH="$RC"
mkdir "$2"
for slot in 1-before 2-after 3-after 4-before;do
  arm=${slot#*-}
  shasum -a 256 -c "$1/$arm.sha" >/dev/null
  for suite in stress fixtures;do
    target="$2/$slot-$suite"
    echo "$slot $suite $(date)"
    python3 -B -m panel.measure "$1/$arm" "$WORK/level6" history/published-direct.csv "$target" "$suite" 12 >"$target.log" 2>&1 || { tail -7 "$target.log";exit 1; }
    tail -2 "$target.log"
  done
  shasum -a 256 -c "$1/$arm.sha" >/dev/null
done
python3 -B -m panel.report "$2" history/published-direct.csv "$2/report.csv"
