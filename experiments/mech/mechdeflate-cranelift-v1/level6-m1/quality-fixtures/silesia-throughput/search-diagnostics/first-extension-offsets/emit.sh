#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/first-extension-offsets"
p="$r/match-result-branches"
b="$r/borrowed-window-search"
g="$r/guarded-history-fill"
tool="$r/parser-spill-attribution/replay/target/release/mech-profiled-block-replay"
mode="$1"
shift
python3 -B "$s/offset-search.py" "$p/word-stores.clif" "$s/$mode.clif" \
    --borrow-generator "$b/borrow-search.py" --fill-generator "$g/fuse-fill.py" \
    --borrow-map "$p/word-stores-witness-map.json" \
    --witness-map "$s/$mode-witness-map.json" "$@" > "$s/$mode-transform.json"
"$tool" "$s/$mode.clif" "$s/$mode-unplaced" lower-inspect > "$s/$mode-inspect.log" 2>&1
python3 -B "$r/guarded-suffix-walk/project-layout.py" "$p/word-stores-native/region.vcode" \
    "$s/$mode-unplaced/region.vcode" "$p/word-stores-profile" "$s/$mode-transform.json" \
    "$s/$mode-profile" > "$s/$mode-placement.json"
"$tool" "$s/$mode.clif" "$s/$mode-native" lower-placed "$s/$mode-profile" > "$s/$mode-emit.log" 2>&1
