# Checked bounded iteration on Apple M1

All 64 candidate tests passed at compiler commit `68d0587c9f1ddea917434184f8b328cc084f8fc4`. The 13 checked-entry tests included a regression case for identifying a collection-source read by its declaring iteration. The standalone runtime-only library and repository checks passed. [Checked entry](checks/checked-entry.log) · [Invocation](checks/compact-invocation.log) · [Runtime](checks/compact-runtime.log) · [Runtime-only check](checks/runtime-only.log)

The linked M1 hosts executed all six sizes of the unchanged stored writer and the seven-byte framing and zero-header controls from source and decoded bytecode. The largest stored stream inflated back to 1,769,446 input bytes. The denied allocation in the second block preserved the previous output and released all 66,772 private bytes. The original v1 objects executed, and all sixteen re-emissions matched. [Bounded-iteration execution](checks/iteration.log) · [v1 compatibility](checks/v1.log) · [Legacy memory](checks/bounded-memory.log) · [Artifacts](artifacts)

The complete encoder required 153,953,280 bytes for its current-visit definition table under the fixed 67,108,864-byte allowance. Source and decoded bytecode reached the same refusal. The repeated read-only graph capture is in progress. [Encoder inventory](encoder-admission-inventory.json)
