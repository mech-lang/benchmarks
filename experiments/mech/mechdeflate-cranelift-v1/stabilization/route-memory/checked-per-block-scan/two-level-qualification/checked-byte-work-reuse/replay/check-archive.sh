#!/usr/bin/env bash
set -euo pipefail
# Arguments must be absolute. This links the C consumer to the relocated
# archive. It performs no compression timing.
here=$(cd "$(dirname "$0")/.." && pwd)
archive=$1
checkout=$2
out=$3
mkdir "$out"
tar -xzf "$archive" -C "$out"
cd "$out"
shasum -a 256 --quiet -c "$here/archive.sha256"
read -r revision tree < "$here/runtime.revision"
test "$(git -C "$checkout" rev-parse "$revision^{tree}")" = "$tree"
git -C "$checkout" show "$revision:libraries/mechdeflate/tests/production-consumer.c" > production-consumer.c
cc -std=c11 -O2 -Wall -Wextra -Werror -Imechdeflate/include production-consumer.c mechdeflate/lib/libmechdeflate.a -liconv -lresolv -lz -o production-consumer 2>consumer.link
./production-consumer > consumer.out
cmp consumer.out "$here/consumer.stdout"
shasum -a 256 --quiet -c "$here/archive.sha256"
