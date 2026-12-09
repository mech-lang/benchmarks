# Packed precode-item writer source certificate

Replay from a compiler checkout containing the precode-item writer proof, using the standard M1 build's `target/release/deps`.

```sh
python3 -B replay-precode-writer.py <compiler-checkout> <standard-build-release-deps> <fresh-results>
```

The replay uses the same release dependency discovery as the stored-writer probe. It assembles the frozen Level 6 source and regenerates the borrowed-prefix dynamic-header witness. The probe verifies all three frozen precode-item writers and the single reduced writer with original and independently decoded artifacts. Seven negative sources keep the producer certificate while refusing the writer when the item count, item row, codeword row, bit packing, index advancement or output carry is changed.

The local writer binds the initialized item row and count to the same producer and the codeword row to the final alphabet visit. It accounts for up to 320 active visits, an unchanged terminal visit and at most two initialized output bytes per append. The correlated bound across one activation is at most 560 appended bytes. The receipt includes the three reads, append, prefix transport and actual compiler sources. The byte size of the caller's initialized prefix and selected copy work are still required for whole-entry admission.
