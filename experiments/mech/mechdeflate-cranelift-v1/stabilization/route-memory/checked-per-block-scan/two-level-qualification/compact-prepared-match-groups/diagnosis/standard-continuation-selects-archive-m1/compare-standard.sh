#!/usr/bin/env bash
set -euo pipefail
trial='/private/tmp/mechdeflate-quick-20261211/continuation-select-archive-builder'
old='/private/tmp/mechdeflate-quick-20261211/level6-scaled-halfword-archive-trial/standard-package'
new="$trial/standard-package"
ref='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery'
export LC_ALL=C
test -s "$new/finished"
shasum -a 256 -c "$new/archive.sha256"
python3 -B '/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/fixture-parity/measure.py' \
    "$ref/level6/fixtures.json" "$trial/batched-level6" --cycles 1 \
    --actor "archive=$old/public-drivers/level6-actor" \
    --actor "candidate=$new/public-drivers/level6-actor" \
    --actor "libdeflate=$ref/level6/inputs/actors/libdeflate" > "$trial/batched-level6.log"
python3 -B - "$trial" "$new" '/private/tmp/mechdeflate-quick-20261211/retained-hot-paths/paired-cursors/time-rebound-phase/measure.py' <<'PY'
from hashlib import file_digest
from pathlib import Path
import json
import sys
trial,package,replay=map(Path,sys.argv[1:])
old_binding=package/"public-drivers/level12-binding.json"
data=json.loads(old_binding.read_text())
obj=package/"relocated/mechdeflate/build/program.o"
with obj.open("rb") as stream:
    data["replacement_object"]={"path":str(obj),"sha256":file_digest(stream,"sha256").hexdigest()}
(trial/"level12-package-binding.json").write_text(json.dumps(data,indent=2)+"\n")
script=replay.read_text()
line='    "candidate_worker": candidate["fixture_worker"]["sha256"],'
assert script.count(line)==1
script=script.replace(line, line + '\n    "candidate_archive": candidate["archive"]["sha256"],')
(trial/"measure-packages.py").write_text(script)
PY
python3 -B "$trial/measure-packages.py" "$ref/level12-fixture-stage" \
    "$old/public-drivers/level12-binding.json" "$trial/level12-package-binding.json" \
    "$trial/batched-level12" > "$trial/batched-level12.log"
python3 -B - "$trial" <<'PY'
from pathlib import Path
import json
import sys

trial=Path(sys.argv[1])
for level in (6,12):
    direct=json.loads((trial/f"standard-package/direct-level{level}.json").read_bytes())
    summary=json.loads((trial/f"batched-level{level}/summary.json").read_bytes())
    subsets={suite:{"wins": test["summary"]["wins"], "ratio":test["summary"]["ratio"]}
             for suite,test in direct["suites"].items()}
    if level==6:
        both={role:len(values["wins_both_directions"]) for role,values in summary.items()}
    else:
        both={role:len(names) for role,names in summary["wins_both_directions"].items()}
    print(level,subsets,both,flush=True)
PY
shasum -a 256 -c "$new/archive.sha256"
