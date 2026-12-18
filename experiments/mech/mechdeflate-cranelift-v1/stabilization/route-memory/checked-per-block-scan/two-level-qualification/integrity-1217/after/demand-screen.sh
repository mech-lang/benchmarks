set -euo pipefail
umask 077;cd "$JOB"
ulimit -c 0
export PYTHONPATH="$RC"
for mode in demand startup;do
  shasum -a 256 -c "worker-$mode/receipt.sha256" >/dev/null
done
cmp worker-demand/src/lib.rs worker-startup/src/lib.rs
python3 -B variants/link-trial.py demand >variants/safety-demand.log 2>&1 || { tail -9 variants/safety-demand.log|cut -c1-140;exit 1; }
test "$(grep -c ' ok$' variants/safety-demand.log)" = 4
grep -q '^415 cases 0 mismatches' variants/safety-demand.log
bash variants/route-compare.sh demand-runs worker-startup/probe worker-demand/probe
