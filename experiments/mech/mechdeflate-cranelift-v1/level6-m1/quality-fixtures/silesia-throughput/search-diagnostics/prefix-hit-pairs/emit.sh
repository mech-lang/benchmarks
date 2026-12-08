#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/prefix-hit-pairs"
b="$r/borrowed-window-search"
g="$r/guarded-history-fill"
tool="$r/parser-spill-attribution/replay/target/release/mech-profiled-block-replay"
mode="$1"
shift
generator=prefix-search.py
if [[ "$mode" == pair-result ]]; then
    generator=pair-result.py
fi
python3 -B "$s/$generator" "$b/borrowed.clif" "$s/$mode.clif" \
    --fill-generator "$g/fuse-fill.py" --borrow-generator "$b/borrow-search.py" \
    --borrow-map "$b/borrowed-transform.json" --witness-map "$s/$mode-witness-map.json" "$@" > "$s/$mode-transform.json"
"$tool" "$s/$mode.clif" "$s/$mode-unplaced" lower-inspect > "$s/$mode-inspect.log" 2>&1
python3 -B "$r/guarded-suffix-walk/project-layout.py" "$b/borrowed-native/region.vcode" \
    "$s/$mode-unplaced/region.vcode" "$b/borrowed-profile" "$s/$mode-transform.json" \
    "$s/$mode-profile" > "$s/$mode-placement.json"
"$tool" "$s/$mode.clif" "$s/$mode-native" lower-placed "$s/$mode-profile" > "$s/$mode-emit.log" 2>&1
