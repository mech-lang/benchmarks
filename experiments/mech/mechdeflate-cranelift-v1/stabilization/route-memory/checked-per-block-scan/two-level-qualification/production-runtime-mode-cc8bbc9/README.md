# M1 linked runtime regression and correction

The linked tests at compiler commit `64cf5f6a8938d2faeaf471e72ef58af95659604b` passed three cases and failed two. Their warnings-as-errors standalone runtime build rejected a constant used only by the compiler. The retained failure log records both failures.

Commit `cc8bbc9d3f32b875b01041a9cb2f4b0eed0a55c9` gates that constant and its re-export on the compiler feature. All five linked tests passed after the correction. All twelve sealed v8 digests match. The exact corrected standard CLI rebuilt in 5m34s and produced the same executable hash as the previous standard CLI. The six archive attempts still refused and emitted no encoder archive.
