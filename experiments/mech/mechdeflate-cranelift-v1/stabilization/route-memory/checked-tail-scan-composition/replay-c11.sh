#!/bin/bash
set -euo pipefail
evidence=$(cd "$(dirname "$0")" && pwd)
round=$(mktemp -d)
echo "$round"
tar -xzf "$evidence/moved-two-scans.tar.gz" -C "$round"
package="$round/moved-two-scans"
limits="$package/native-compile-limits.json"
expected=$(python3 - "$evidence/pins.json" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    print(json.load(f)["release_inputs_sha256"]["libraries/mechdeflate/native-compile-limits.json"])
PY
)
echo "$expected  $limits" | shasum -a 256 -c -
python3 "$evidence/verify-package.py" "$package" "$limits"
mkdir "$round/independent-caller"
cd "$round/independent-caller"
cp "$evidence/consumer.c" "$evidence/receipt.h" .
cc -std=c11 -Wall -Wextra -Werror -I"$package/include" consumer.c \
  "$package/lib/libmultiple_tails.a" -liconv -lresolv -Wl,-map,consumer.map -o consumer
./consumer
shasum -a 256 "$package/lib/libmultiple_tails.a" consumer.map consumer
