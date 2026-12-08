#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/match-result-branches"
p="$r/admitted-search-guards"
b="$r/borrowed-window-search"
g="$r/guarded-history-fill"
tool="$r/parser-spill-attribution/replay/target/release/mech-profiled-block-replay"
mode="$1"
shift
if [[ "$mode" == word-stores ]]; then
    python3 -B "$s/word-store-trial.py" "$p/admitted.clif" "$s/$mode.clif" \
        --coalesce "$r/word-output-stores/coalesce-output.py" \
        --borrow-map "$p/admitted-witness-map.json" \
        --witness-map "$s/$mode-witness-map.json" > "$s/$mode-transform.json"
else
    python3 -B "$s/match-branches.py" "$p/admitted.clif" "$s/$mode.clif" \
        --borrow-generator "$b/borrow-search.py" --fill-generator "$g/fuse-fill.py" \
        --forwarder "$r/forwarded-parser-context/forward-context.py" \
        --borrow-map "$p/admitted-witness-map.json" \
        --witness-map "$s/$mode-witness-map.json" "$@" > "$s/$mode-transform.json"
fi
"$tool" "$s/$mode.clif" "$s/$mode-unplaced" lower-inspect > "$s/$mode-inspect.log" 2>&1
python3 -B "$r/guarded-suffix-walk/project-layout.py" "$p/admitted-native/region.vcode" \
    "$s/$mode-unplaced/region.vcode" "$p/admitted-profile" "$s/$mode-transform.json" \
    "$s/$mode-profile" > "$s/$mode-placement.json"
"$tool" "$s/$mode.clif" "$s/$mode-native" lower-placed "$s/$mode-profile" > "$s/$mode-emit.log" 2>&1
