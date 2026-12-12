#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
focus=bounds-screen
test ! -e "$focus"
quiet_samples=0
while [ "$quiet_samples" -lt 2 ]; do
    active=$(ps -Ao pcpu,comm | awk '$1 >= 30 && $2 !~ /(^|\/)(ps|awk)$/')
    if [ -z "$active" ]; then
        quiet_samples=$((quiet_samples + 1))
    else
        quiet_samples=0
    fi
    date -u >> focused-host-load.log
    printf '%s\n' "${active:-no process at 30 percent CPU}" >> focused-host-load.log
    if [ "$quiet_samples" -lt 2 ]; then sleep 5; fi
done
python3 -B "/private/tmp/mechdeflate-quick-20261211/standard-empty-payload-rbit/measure-packages.py" "/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery/level12-fixture-stage"     "/private/tmp/mechdeflate-quick-20261211/standard-empty-payload-rbit/standard-package/public-drivers/level12-binding.json"     "$PWD/fixture-byte-table-weighted/binding.json" "$PWD/$focus"     128-biased-dynamic 16384-distribution-change prefix-natural-1024 reymont-prefix-1024     prefix-random-8192 prefix-random-16384 prefix-random-262144 prefix-random-1048576 prefix-natural-1048576
