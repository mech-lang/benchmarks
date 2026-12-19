# Equal setup v3

The primary result is the joint verdict on both reused and both fresh lifetimes for each level. The 81 fixtures and 12 full files at each level use the pinned published.csv order and exact reference streams. All 372 median ratios of Mech to libdeflate must be at most one. Ties pass. Any missing, extra or reordered observation or stream discrepancy invalidates the run. This is a descriptive timing gate with no confidence claim. The older formal protocols and matched v1 remain historical.

One process runs the four matched roles in rotating order for 12 rounds per fixture and four per full file. Each batch performs max(1, min(512, floor(32768/(length+1)))) calls. Reuse creates both contexts outside timing. Fresh creates and destroys each context inside every call. Both include output allocation, prefix copy and release. Preflight and postflight verify inflate, prefix and pinned body identities for every role. CLOCK_MONOTONIC_RAW measures each batch. CLOCK_PROCESS_CPUTIME_ID brackets the wall reads and includes all worker CPU. Thread count is one caller plus observed pthread starts per call, maximum batch average. CPU and elapsed columns give median ns per call. Raw fields after batch are round, position, role, calls, total output bytes, elapsed ns, process CPU ns and worker starts. Roles 0 to 3 are Mech reused, Mech fresh, C reused, C fresh.

An additional diagnostic alternates eight-literals and empty on every call, at both levels and lifetimes. Compare reused elapsed time with the mean of the two fixed cases. The shared loan uses the larger capacity in the alternating sequence. Keep this diagnostic separate from the 93-case denominators.

Build with Python 3.14 on macOS using the same relocated library, peer object directory and Level 6 fixture stage as matched v1. Commit this plan, sources and each freeze before collection. Run once per build, keep failures, and use new output directories. The first freeze measures the unchanged tuned qualification 04. No default build or new compiler result is implied.

```sh
python3 -B build.py "$PACKAGE" "$ARCHIVE_SHA" "$PEER" "$WORKER"
python3 -B qualify.py freeze "$PLAN" --worker "$WORKER" --compiler "$CLI"
# Commit before collecting.
python3 -B qualify.py collect "$PLAN" --worker "$WORKER" --compiler "$CLI" --inputs "$STAGE" --output "$NEW"
# Replay raw.txt in a fresh directory with no ledger or report.
python3 -B qualify.py replay "$PLAN" --output "$REPLAY"
```
