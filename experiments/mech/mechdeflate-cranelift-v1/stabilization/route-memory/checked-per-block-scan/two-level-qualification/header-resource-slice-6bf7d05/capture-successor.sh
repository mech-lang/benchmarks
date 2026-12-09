#!/usr/bin/env bash
set -euo pipefail

checkout=$(cd "${1:?path to compiler checkout}" && pwd)
compiler=$(cd "$(dirname "${2:?path to release executable}")" && pwd)/$(basename "$2")
root=${3:?fresh results directory}
recipe=$(cd "${4:?path to the two-level qualification recipe}" && pwd)
here=$(cd "$(dirname "$0")" && pwd)

mkdir "$root"
root=$(cd "$root" && pwd)
frozen_code=0
bash "$recipe/replay-frontiers.sh" "$checkout" "$compiler" "$root/frozen" alphabet-witness \
    || frozen_code=$?
printf '%s\n' "$frozen_code" > "$root/frozen.exit"
cd "$checkout"

capture() {
    local dest=$1
    local source=$2
    local config=$3
    local limits=libraries/mechdeflate/native-compile-limits.json
    local code=0
    shasum -a 256 "$compiler" > "$dest/compiler.sha256"
    git show -s --format='%H %T' HEAD > "$dest/compiler.revision"
    shasum -a 256 "$source" "$config" "$limits" > "$dest/inputs.sha256"
    local command
    printf -v command '%q ' "$compiler" --no-config build "$source" --backend cranelift \
        --emit compact-library --compiler-config "$config" --native-compile-limits "$limits" \
        --out "$dest/package"
    printf '%s\n' "${command% }" > "$dest/build.command"
    "$compiler" --no-config build "$source" --backend cranelift \
        --emit compact-library --compiler-config "$config" --native-compile-limits "$limits" \
        --out "$dest/package" > "$dest/build.stdout" 2> "$dest/build.stderr" || code=$?
    printf '%s\n' "$code" > "$dest/build.exit"
    printf '%s exit %s\n' "$(basename "$dest")" "$code"
}

mkdir "$root/scan-work" "$root/stored-writer" "$root/dynamic-header" "$root/literal-quad"
scan="$root/scan-work/scan_work.mec"
stored="$root/stored-writer/stored_writer_frontier.mec"
dynamic="$root/dynamic-header/dynamic_header_writer_frontier.mec"
literal="$root/literal-quad/literal_quad_writer_frontier.mec"
python3 -B "$recipe/reduce-level12-scan-work.py" \
    libraries/mechdeflate/mechdeflate.mec "$scan"
python3 -B "$here/stored-writer/reduce-stored-writer.py" \
    "$checkout" "$stored"
python3 -B "$here/stored-writer/reduce-dynamic-header-writer.py" \
    "$checkout" "$dynamic"
python3 -B "$here/stored-writer/reduce-literal-quad-writer.py" \
    "$checkout" "$literal"
capture "$root/scan-work" "$scan" libraries/mechdeflate/compiler.mcfg
capture "$root/stored-writer" "$stored" "$recipe/../entry-composition/compiler.mcfg"
capture "$root/dynamic-header" "$dynamic" "$recipe/../entry-composition/compiler.mcfg"
capture "$root/literal-quad" "$literal" "$recipe/../entry-composition/compiler.mcfg"

exit "$frozen_code"
