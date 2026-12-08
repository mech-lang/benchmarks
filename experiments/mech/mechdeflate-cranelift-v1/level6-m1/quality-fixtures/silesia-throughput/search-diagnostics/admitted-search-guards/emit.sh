#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/admitted-search-guards"
p="$r/prefix-hit-pairs"
b="$r/borrowed-window-search"
tool="$r/parser-spill-attribution/replay/target/release/mech-profiled-block-replay"
mode=admitted
python3 -B "$s/search-admission.py" "$p/pair-result.clif" "$s/$mode.clif" \
    --borrow-generator "$b/borrow-search.py" --borrow-map "$p/pair-result-witness-map.json" \
    --witness-map "$s/$mode-witness-map.json" > "$s/$mode-transform.json"
"$tool" "$s/$mode.clif" "$s/$mode-unplaced" lower-inspect > "$s/$mode-inspect.log" 2>&1
python3 -B "$r/guarded-suffix-walk/project-layout.py" "$p/pair-result-native/region.vcode" \
    "$s/$mode-unplaced/region.vcode" "$p/pair-result-profile" "$s/$mode-transform.json" \
    "$s/$mode-profile" > "$s/$mode-placement.json"
"$tool" "$s/$mode.clif" "$s/$mode-native" lower-placed "$s/$mode-profile" > "$s/$mode-emit.log" 2>&1
