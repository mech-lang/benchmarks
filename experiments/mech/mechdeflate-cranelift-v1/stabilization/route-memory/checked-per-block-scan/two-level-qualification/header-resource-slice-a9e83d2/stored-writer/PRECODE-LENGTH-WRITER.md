# Precode-length writer source certificate

Replay from a compiler checkout containing both precode writer proofs, using the standard M1 build's `target/release/deps`.

```sh
python3 -B replay-precode-length-writer.py <compiler-checkout> <standard-build-release-deps> <fresh-results>
```

The probe assembles frozen Level 6 and generates the same dynamic-header witness used for the precode-item proof. It verifies three frozen length writers and one reduced writer in original and independently decoded form. Eight mutations leave the trim and item proofs available while invalidating the length writer or its output transport.

The length writer starts at index one and receives the explicit width count from the certified trim. It reads the same permutation and phase-two codeword row, adds at most 54 bits in registers and returns the final register pair without writing the byte row. The two surrounding flushes and the item writer add at most 575 initialized bytes to the entering output prefix on a successful path. Admission still needs that prefix's initialized extent and selected helper copy costs.
