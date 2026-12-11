#!/usr/bin/env bash
set -euo pipefail
root=$1
trial=$2
release=$3
reference=$4
drivers=$5
previous=$root/scoped-cli-verified/package-run/relocated/mechdeflate
prior=$root/runtime-carry/runtime-history.a
candidate=$trial/runtime.a
allocator=$root/runtime-carry/allocator.o
p6=$previous/levels/6/program.o
p12=$previous/build/program.o
expected=$reference/level6/inputs/reference
inc=$previous/include
shasum -a 256 "$prior" "$candidate" "$allocator" "$p6" "$p12" > "$trial/inputs.sha256"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" -c "$drivers/fixture-public-abi.c" \
    -o "$trial/public-abi.o"
for role in prior candidate; do
    runtime=$prior
    if [ "$role" = candidate ]; then runtime=$candidate; fi
    cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" "$root/work-denied-latency.c" \
        "$p6" "$p12" "$allocator" "$runtime" -liconv -lresolv \
        "-Wl,-map,$trial/$role-denial.map" -o "$trial/$role-denial" 2>"$trial/$role-denial.link"
    cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" -I"$drivers" "$root/one-cpu.c" \
        "$trial/public-abi.o" "$expected/encoder.o" "$expected/libdeflate-alloc.o" "$expected/libdeflate-arm.o" \
        "$p6" "$p12" "$allocator" "$runtime" -liconv -lresolv \
        "-Wl,-map,$trial/$role.map" -o "$trial/$role" 2>"$trial/$role.link"
done
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" libraries/mechdeflate/tests/production-consumer.c \
    "$p6" "$p12" "$allocator" "$candidate" -liconv -lresolv -lz \
    "-Wl,-map,$trial/consumer.map" -o "$trial/consumer" 2>"$trial/consumer.link"
"$trial/consumer" > "$trial/consumer.stdout"
cmp "$trial/consumer.stdout" "$root/scoped-history-evidence/consumer.stdout"
for role in prior candidate; do
    "$trial/$role-denial" 6 > "$trial/$role-denial-6.tsv"
done
for role in candidate prior; do
    "$trial/$role-denial" 12 > "$trial/$role-denial-12.tsv"
done
for role in prior candidate; do
    python3 -B "$root/quick-cpu.py" "$release" "$reference" "$trial/$role" "$trial/$role-6.json" 6 fixtures
done
for role in candidate prior; do
    python3 -B "$root/quick-cpu.py" "$release" "$reference" "$trial/$role" "$trial/$role-12.json" 12 fixtures
done
shasum -a 256 --quiet -c "$trial/inputs.sha256"
python3 -B - "$trial" <<'PY'
import json
import statistics
import sys
from pathlib import Path
p = Path(sys.argv[1])
for level in [6, 12]:
    for role in ["prior", "candidate"]:
        f = p / f"{role}-denial-{level}.tsv"
        rows = [tuple(map(int, row.split())) for row in f.read_text().splitlines()]
        assert len(rows) == 64
        timing = json.loads((p / f"{role}-{level}.json").read_text())["suites"]["fixtures"]["summary"]
        print(level, role, "miss", statistics.median(x[1] for x in rows[1:]),
              "hit", statistics.median(x[2] for x in rows),
              "wins", timing["wins"], "ratio", timing["ratio"])
PY
