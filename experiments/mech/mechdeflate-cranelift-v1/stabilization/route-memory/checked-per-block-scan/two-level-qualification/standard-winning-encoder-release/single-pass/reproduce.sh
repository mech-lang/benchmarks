#!/bin/bash
# Set RELEASE, REF, PUBLIC_DRIVERS and OUT to the prepared release run, reference
# recovery directory, public driver sources and a fresh output path on the M1.
set -eu
cd "$(dirname "$0")"
mkdir "$OUT"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$PUBLIC_DRIVERS" -I"$RELEASE/relocated/mechdeflate/include" \
  one.c "$RELEASE/public-drivers/fixture-public-abi.o" "$REF/level6/inputs/reference/"{encoder,libdeflate-alloc,libdeflate-arm}.o \
  "$RELEASE/relocated/mechdeflate/lib/libmechdeflate.a" -liconv -lresolv -o "$OUT/one"
python3 one-silesia.py "$RELEASE" "$REF" "$OUT/silesia-once.json"
python3 quick.py "$RELEASE" "$REF" "$OUT/one" "$OUT/quick12.json" 12 fixtures
python3 quick.py "$RELEASE" "$REF" "$OUT/one" "$OUT/quick6.json" 6 fixtures silesia
python3 check-silesia.py "$RELEASE" "$REF" "$OUT/silesia-once.json" "$OUT/checked-silesia.json"
