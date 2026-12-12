# Level 12 deferred literal pricing on M1

The checked Level 12 diagnostic C11 link won 80 of 81 fixtures in both traversal
directions against pinned libdeflate. The two labels for the same 1 KiB input
and the 1 MiB random input both moved into the winning set. The remaining
16 KiB distribution-change input took 0.71% and 0.35% longer than libdeflate.
Every Mech observation matched its frozen stream and independently inflated.
[Full results](price-full-fixtures/summary.json) · [Forward observations](price-full-fixtures/forward.jsonl.gz) · [Reverse observations](price-full-fixtures/reverse.jsonl.gz)

The fixed-price pass establishes the price a literal-only plan must beat.
The entropy calculation can discard the literal alternative as soon as its
partial sum reaches that price. Every remaining contribution is nonnegative. The 1 KiB input has a 4,769-bit literal-only lower bound
and an admissible fixed path of 4,311 bits. The admission change ties code
reuse to whether the preceding visit actually built the tables.
[Stream witness](literal-bound-witness.json) · [Source patch](early-exit-pricing.patch.gz) · [Admission patch](parse-pass-proof.patch.gz)

The source edits moved the composed cost phase from 3022 to 3026. The saved
register weights carried over with all 294 block successors and opcode
sequences intact. The machine-code block offsets also matched.
[Phase mapping](first-phase-rebindings.json) · [Register correspondence](cost-profile-correspondence.json)

The separate ceiling candidate avoids a scan when its maximum possible
result falls below the fixed price. The same 16 KiB case remained a loss in
that focused screen. The first pricing screen and the alphabet sampling
screen also retained their losses.
[Ceiling](price-ceiling/summary.json) · [Original settings](price-original-config/summary.json) · [Alphabet sampling](alphabet-early-exit/summary.json)

The comparison used diagnostic relinks of the current archive with the
Level 6 object and runtime held fixed. The observations in this directory
cover Level 12 fixtures. The previous standard package has the applicable
Level 6 and Silesia qualification.
[Standard archive and results](../standard-continuation-selects-archive-m1/README.md)

Apply the source and admission patches at the pinned compiler revision.
The early-exit profile config uses the original profile files plus the new
digest in this directory. The raw observations include exact executable,
object, archive, reference and input inventory hashes, all actor-slot
orders and all per-call measurements.
[Compiler base](https://github.com/mech-lang/mech/commit/b0be4f664728d62deb7168da822dfee0a05b9d85) · [Measurement script](measure-packages.py)
