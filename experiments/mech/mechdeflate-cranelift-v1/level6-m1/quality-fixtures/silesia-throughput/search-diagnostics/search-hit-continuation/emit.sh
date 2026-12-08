#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/search-hit-continuation"
prior="$root/position-search"
guard="$root/guarded-history-fill"
replay="$root/parser-spill-attribution/replay"
tool="$replay/target/release/mech-profiled-block-replay"
mode="$1"
shift
python3 -B "$stage/emit-fast-search.py" "$guard/scalar-parser.clif" "$stage/$mode.clif" \
    --original "$prior/position-search.py" --fill-generator "$guard/fuse-fill.py" \
    --route-generator "$stage/route-fill.py" --source-sha256 c5bcf4354eb07835968af5ff0a3c8d458c9ddbc6fcf532e3b1ccfcddad7e6370 "$@" > "$stage/$mode-transform.json"
"$tool" "$stage/$mode.clif" "$stage/$mode-unplaced" lower-inspect > "$stage/$mode-inspect.log" 2>&1
python3 -B "$root/guarded-suffix-walk/project-layout.py" "$guard/scalar-native/region.vcode.gz" \
    "$stage/$mode-unplaced/region.vcode" "$guard/scalar-profile" "$stage/$mode-transform.json" \
    "$stage/$mode-profile" > "$stage/$mode-placement.json"
"$tool" "$stage/$mode.clif" "$stage/$mode-native" lower-placed "$stage/$mode-profile" > "$stage/$mode-emit.log" 2>&1
cat "$stage/$mode-placement.json"
