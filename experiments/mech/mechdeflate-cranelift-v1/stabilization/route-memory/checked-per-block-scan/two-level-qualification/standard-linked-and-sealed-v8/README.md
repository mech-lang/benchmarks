# Linked regressions and sealed v8 compatibility

On compiler source 1d2c3450, all five linked regressions passed using the artifact catalog from the standard release build. The pinned and generality fixtures have the same 12 sealed digests in both source and decoded bytecode forms. The recorded digest file matches the tracked seal byte for byte.

The commands, output log, and actual emitted artifacts are included. The standard CLI and build records are in the [scan receipt](../standard-reduced-scan-c11/).
