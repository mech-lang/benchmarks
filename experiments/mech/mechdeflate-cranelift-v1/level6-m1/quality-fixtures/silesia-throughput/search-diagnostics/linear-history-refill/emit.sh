#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/linear-history-refill"
p="$r/search-hit-continuation"
g="$r/guarded-history-fill"
tool="$r/parser-spill-attribution/replay/target/release/mech-profiled-block-replay"
mode="$1"
extra=()
if [[ "$mode" == kernel ]]; then
    extra=(--kernel "$s/helper.clif")
fi
python3 -B "$s/linear-refill.py" "$p/wide.clif" "$s/$mode.clif" --fill-generator "$g/fuse-fill.py" \
    --fill-map "$g/scalar-transform.json" --mode "$mode" "${extra[@]}" > "$s/$mode-transform.json"
"$tool" "$s/$mode.clif" "$s/$mode-unplaced" lower-inspect > "$s/$mode-inspect.log" 2>&1
python3 -B "$r/guarded-suffix-walk/project-layout.py" "$p/wide-native/region.vcode" \
    "$s/$mode-unplaced/region.vcode" "$p/wide-profile" "$s/$mode-transform.json" \
    "$s/$mode-profile" > "$s/$mode-placement.json"
"$tool" "$s/$mode.clif" "$s/$mode-native" lower-placed "$s/$mode-profile" > "$s/$mode-emit.log" 2>&1
if [[ "$mode" == kernel ]]; then
    "$tool" "$s/helper.clif" "$s/helper-native" lower-inspect > "$s/helper-emit.log" 2>&1
fi
