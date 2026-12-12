#!/usr/bin/env bash
set -euo pipefail
job='/private/tmp/mechdeflate-quick-20261211/striped-index-archive-builder'
base='/private/tmp/mechdeflate-quick-20261211/official-archive-builder'
test -s "$job/standard-package/stack-boundary.stdout"
python3 -B "$job/verify-striped-package.py" "$job" "$base" '/private/tmp/mechdeflate-quick-20261211/parallel-index-production' '/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery'
bash "$job/compare-standard.sh"
python3 -B '/private/tmp/mechdeflate-quick-20261211/screen-checked-archive-pairs.py' '/private/tmp/mechdeflate-quick-20261211/evidence/oracles' '/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery' \
    "$base/standard-package/one" "$job/standard-package/one" "$job/paired-xray" 12 x-ray
