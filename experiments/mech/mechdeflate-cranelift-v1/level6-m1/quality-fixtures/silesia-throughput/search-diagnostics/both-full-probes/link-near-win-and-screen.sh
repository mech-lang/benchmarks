#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/short-numeric-phase"
h="$r/hot-output-appends"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
tool="$r/parser-spill-attribution/replay/target/release/mech-profiled-block-replay"
parent=hot-full-match
mode="$1"
case "$mode" in
    both-full-probes)
        parser=hot-both-full-probes
        coalesce="$r/word-output-stores/coalesce-output.py"
        python3 -B "$s/lazy-full-match-first.py" "$h/$parent.clif" "$h/$parent-witness-map.json" \
            "$h/$parser.clif" "$h/$parser-witness-map.json" --coalesce "$coalesce" \
            --reuse "$h/word-buffer-reuse.py" > "$h/$parser-transform.json"
        "$tool" "$h/$parser.clif" "$h/$parser-unplaced" lower-inspect > "$h/$parser-inspect.log" 2>&1
        python3 -B "$r/guarded-suffix-walk/project-layout.py" "$h/$parent-native/region.vcode" \
            "$h/$parser-unplaced/region.vcode" "$h/$parent-profile" "$h/$parser-transform.json" \
            "$h/$parser-profile" > "$h/$parser-placement.json"
        "$tool" "$h/$parser.clif" "$h/$parser-native" lower-placed "$h/$parser-profile" > "$h/$parser-emit.log" 2>&1
        python3 -B "$h/check-prefix.py" "$h/$parser-witness" --tool "$tool" --parser "$h/$parser.clif" \
            --borrow-map "$h/$parser-witness-map.json" \
            --search-map "$r/search-hit-continuation/wide-transform.json" > "$h/$parser-witness.log" 2>&1
        /bin/zsh "$h/link-only.sh" "$parser"
        base="$h/$parser"
        ;;
    *)
        print -u2 "Unknown candidate $mode"
        exit 2
        ;;
esac
candidate="$s/$mode"
mkdir "$candidate"
python3 -B "$s/patch-short-phase.py" "$base/program.o" "$s/original-phase.bin" \
    "$s/short-contiguous-native/region.bin" "$candidate/program.o" \
    --object-tools "$r/parser-spill-attribution/replay/replace-region.py" > "$candidate/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$candidate/program.o" \
    "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" \
    -o "$candidate/worker" > "$candidate/link.log" 2>&1
python3 -B "$s/check-short-link.py" "$base/worker" "$candidate/worker" "$s/short-contiguous-native/region.bin" \
    "$candidate/object-report.json" --link-tools "$r/guarded-history-fill/check-link.py" \
    --anchor-tools "$r/linear-history-refill/check-anchor.py" > "$candidate/link-check.json"
python3 -B "$s/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$suite/silesia" "$mode" --mech > "$candidate/verified.log" 2>&1
python3 -B "$r/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$s/full-match-and-contiguous/worker" "$candidate/worker" ./libdeflate "$s/$mode-timing" \
    --focus reymont xml webster dickens > "$s/$mode-timing.log" 2>&1
