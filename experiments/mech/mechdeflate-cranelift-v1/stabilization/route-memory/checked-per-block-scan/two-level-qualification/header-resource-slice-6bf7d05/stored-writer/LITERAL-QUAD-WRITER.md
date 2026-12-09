# Literal-quad writer source certificate

Replay from the compiler checkout containing the stored, precode and literal-quad proofs, using the standard M1 build's `target/release/deps` directory.

```sh
python3 -B replay-literal-quad-writer.py <compiler-checkout> <standard-build-release-deps> <fresh-results>
```

The reducer keeps the literal caller's actual clipped spans, a stored branch, the invariant empty token row, and the fixed-code literal payload and end-symbol writer. It removes the other production routes. The replay verifies the frozen writer and reduced witness in both original and independently decoded form. Nine negative sources retain the stored proof while refusing invalid loop stride, rank progress, access, codebook and output carry.

At each child visit the source has either four input bytes or a uniformly guarded final group of one to three. The loop advances by four only while bytes remain inside its clipped block. The two codebook arms supply 320 initialized words and each payload lookup addresses a byte symbol. The current row is carried from the eight-byte append or its unchanged branch through the latch and finish, and reaches the caller's end-symbol accumulator.

The writer grows the initialized prefix by at most `8 × ceil(block_bytes / 4)`. The end-symbol append and final flush still need a terminal-only owner and effect proof. Whole-entry admission also needs the incoming prefix's initialized extent and accounting for the selected copies and final publication.
