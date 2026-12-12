#!/usr/bin/env bash
set -euo pipefail
log=$1
quiet=0
while [ "$quiet" -lt 2 ]; do
    active=$(ps -Ao pcpu,comm | awk '$1 >= 30 && $2 !~ /(^|\/)(ps|awk)$/')
    if [ -z "$active" ]; then quiet=$((quiet + 1)); else quiet=0; fi
    date -u >> "$log"
    printf '%s\n' "${active:-no process at 30 percent CPU}" >> "$log"
    if [ "$quiet" -lt 2 ]; then sleep 5; fi
done
