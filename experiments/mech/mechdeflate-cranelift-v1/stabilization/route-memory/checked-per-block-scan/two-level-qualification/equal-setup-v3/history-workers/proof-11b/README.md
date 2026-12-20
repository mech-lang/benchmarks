# Packing and history worker verification on Apple M1

The compiler at [ed0dc70d65](https://github.com/mech-lang/mech/commit/ed0dc70d65) reads the shifts and masks from the Mech program. It proves disjoint bounds for lengths, distances, positions, cached recipes and bucket indices. The proof checks the writers and histogram readers against the producers. Prepared match workers receive both shifts through their versioned interface. Their sampler and lazy decision still run the program's own code.

## Why the position fits

An early attempt used the full input length as the largest position. The medium path can see 65,538 bytes. The first and deferred searches both require five bytes to remain before a hit, so the largest possible recorded start is 65,533. The compiler now subtracts the smaller of the two proved remaining extents with checked arithmetic, then verifies the result against the gap between source fields. The field may be full, but cannot spill into the next one.

* [Default](default-code-11b.txt) and [tuned](tuned-code-11b.txt) instruction bytes at both levels match the previous release experiment at ea394ed77b. This comparison covers the object code section. The runtime interface and metadata changed. The previous [full timing comparison](../comparison-10/README.md) still belongs to the earlier build.
* [Renaming](extra11b.log) changes both entry identifiers and the source function names. The two code sections compare byte for byte. The serial control also excludes both worker providers. The [serial configuration](serial-11b.mcfg) was reproduced with [serial_config.py](../../size-sweep/serial_config.py).
* The [alternate program](https://github.com/mech-lang/mech/blob/ed0dc70d65/libraries/mechdeflate/tests/check_alternate_history.py) uses a 130-byte maximum match, 16 KiB window, 286-symbol alphabet and an eight-bit length field. The position starts one bit earlier. Its custom sampler and lazy scoring also differ. The [independent decoder](alttest11b.log) verified 15,995 matches across seven inputs, with a longest match of 130 and a farthest distance of 16,379. Serial and threaded outputs matched. [Changing one reader alone](negative-11b.log) caused [writer proof refusal](mismatch.json).
* The [focused Rust run](test11b-result.log) passed 355 tests. The [tuned](checks11b/), [default](checksdefault11b/) and [serial](checksserial11b/) C checks cover the public consumer, capacity comparisons, denial with retained output, concurrent binding and shared contexts. The raw linker diagnostics include the platform warnings for the generated objects.

## Scope and reproduction

The pinned source change adds 513 and removes 248 lines under the compiler, adds 78 and removes 25 under the runtime, and adds 32 and removes one in the package tests and instructions. The compiler and runtime totals include their inline unit tests. No production Mech source, configuration or limit changed.

The [input hashes](inputs.sha256) cover the programs, settings, limits and checked objects. [Emission records](verify11b.log) also include a comparison with the older build 8. The alternate source's code changes with its field widths. The package build stopped intentionally after both checked objects and host source were emitted. An independent [runtime build](runtime-trial-11b.log) and [link](../link_host.py) used the package's MECH_INLINE_OWNER_RECORDS=12. This avoids a second Cargo target on a space-constrained host. These local correctness checks do not certify a distributed release or another machine.

See [tuned](11b-manifest.json), [serial](serial11b-manifest.json) and [default](default11b-manifest.json) manifests. The [size experiment](../../size-sweep/SWEEP.md) freezes the two measured builds separately. Both use the same compiler, the original limits and the original C peer.
