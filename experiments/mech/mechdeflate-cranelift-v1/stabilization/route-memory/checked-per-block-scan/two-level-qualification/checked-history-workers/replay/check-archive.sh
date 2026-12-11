#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
archive=$1
checkout=$2
corpus=$3
out=$4
mkdir "$out"
tar -xzf "$archive" -C "$out"
cd "$out"
shasum -a 256 --quiet -c "$here/archive.sha256"
read -r rev tree <"$here/compiler.revision"
test "$(git -C "$checkout" rev-parse "$rev^{tree}")" = "$tree"
git -C "$checkout" show "$rev:libraries/mechdeflate/tests/production-consumer.c" > production-consumer.c
inc=mechdeflate/include
lib=mechdeflate/lib/libmechdeflate.a
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" production-consumer.c "$lib" -liconv -lresolv -lz \
    -o production-consumer 2> consumer.link
./production-consumer > consumer.stdout
cmp consumer.stdout "$here/consumer.stdout"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" "$here/replay/verify-scoped-public.c" "$lib" \
    -liconv -lresolv -pthread -o verify-concurrent 2> concurrent.link
./verify-concurrent "$corpus/x-ray" "$corpus/xml"
for f in "$here"/concurrency/*.sha256; do
    shasum -a 256 -c "$f"
done
shasum -a 256 --quiet -c "$here/archive.sha256"
