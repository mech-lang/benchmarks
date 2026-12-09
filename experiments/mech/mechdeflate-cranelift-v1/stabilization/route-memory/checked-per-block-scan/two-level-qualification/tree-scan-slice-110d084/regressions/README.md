# Tests on compiler 110d084

The focused harness passed 21 tests using the standard release compiler's
Cranelift library. Its retained source and independently decoded checks cover
all three Huffman call sites, scan entry and capacity, checkpoint carry and
preserved-shape rebase.

The normal unit executable passed 23 checked-entry tests and 23 invocation
tests. The linked fixture executable passed five more tests. Together these
retain the 50 prior regressions and the numerical phase-cost check. The
packaging harness passed seven tests, including the shared limits snapshot.
The commands and checksums identify each harness and executable.

The linked fixtures regenerated all 12 sealed v8 digests. The verifier rejected
incorrect and additional sampler reads and equal but incorrect artifact
digests. Checkpoint, archive-binding negatives and the repository boundary
audit also passed.
