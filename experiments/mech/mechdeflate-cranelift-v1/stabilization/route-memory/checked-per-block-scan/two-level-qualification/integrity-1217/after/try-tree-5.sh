set -euo pipefail
cd "$JOB"
umask 077
export CARGO_BUILD_JOBS=1 CARGO_NET_OFFLINE=true RUSTUP_TOOLCHAIN=nightly-2026-03-03
config="$M0/libraries/mechdeflate"
"$JOB/trial-proof/target-closeout/release/mech" --no-config build "$JOB/variants/tree/mechdeflate.mec" \
  --backend cranelift --emit compact-library --compiler-config "$config/compiler.mcfg" \
  --native-compile-limits "$config/native-compile-limits.json" --out "$JOB/variants/tree-trial-5"
