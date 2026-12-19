# Checked default and alternate libraries on Apple M1

The compiler at [ea394ed77b](https://github.com/mech-lang/mech/commit/ea394ed77b) admitted both original programs with [only the configuration schema](default.mcfg) under the release limits. No source, tuning or limit changes entered those inputs. The earlier [6b timings](../comparison-6b/README.md) still refer to the previous compiler.

The first default failure concerned the guard for packed input reads. The emitter now keeps local checks when it cannot reuse the admitted window. The next failure exposed an append without a source marker, followed by unaccounted owner traffic during numeric growth. A checked numeric append now uses a proved traversal count and an entry capacity guard. When the guard fails, execution resumes the source before the first write. Grouped append lowering marks just the new instructions, leaving the scalar binding unique. [Level 12 and Level 6 emission](default10.txt) used the same schema.

* The [public C consumer](production-consumer.log) verified inflation, prefix preservation and work and memory boundaries for both levels.
* [Capacity and retained results](check-inline.log) covered 8,245 comparisons and 24,735 denied calls per level.
* [Eight-thread sharing](shared-context.log) covered 1,024 calls per level. [Concurrent binding](concurrent.log) covered 384 attempts.

The [alternate program](https://github.com/mech-lang/mech/blob/ea394ed77b/libraries/mechdeflate/tests/check_alternate_history.py) has a 130-byte match cap, 16 KiB history, an 8 KiB tile, a 286-symbol literal/length alphabet and different sampler and lazy score settings. An unnecessary admission filter used to require a nested stored loop. The independent return proof can now run without that loop. It still requires complete coverage and exact result publication. [Both entries](alternate10.txt) use identical program bytes with worker counts zero and two.

## Verification boundary

These are correctness checks. The normal compiler emitted the checked objects, header and host source. A local harness then stopped before Cargo packaging and linked those files to the independent release runtime with the package setting `MECH_INLINE_OWNER_RECORDS=12`. This avoided a second Cargo target on a nearly full disk. The [compiler](compiler10.sha256), [input and object hashes](inputs.sha256), [runtime commands](runtime-build.txt) and [default host link](default-link.txt) identify the inputs. The runtime was built earlier from the same runtime source. The intervening changes were compiler and test changes. The [in-tree commands](https://github.com/mech-lang/mech/blob/ea394ed77b/libraries/mechdeflate/tests/README.md) also run Cargo packaging on a machine with room for the temporary build.

## Final rerun

The [independent bitstream reader](alternate.txt) checked 15,995 matches across seven inputs. The longest match reached 130 bytes and the farthest distance reached 16,379 bytes. Serial and parallel streams were byte-identical and inflated back to the input. The parallel build started zero workers at 32,771 bytes, one at 32,772, and two on the three larger inputs. The serial build never started a worker. [Object hashes and symbol checks](checked-objects.txt) include instruction comparisons against the preceding tuned and alternate builds.

All [352 focused Rust tests](focused.txt) passed with two test threads. The initial unoptimized test link exhausted disk space. The retry used size optimization, 12 code generation units, debug assertions and overflow checks. The test binary is separate from the release measurements.

## Tuned equal-setup retest

The [tuned run](../../results/m1-native10/README.md) won 354 of 372 comparisons. Fresh contexts won 81 of 81 fixtures at each level. Reuse won 70 of 81 at Level 6 and 76 of 81 at Level 12. Level 6 won 11 of 12 full files with each setup and Level 12 won 12 of 12 with each setup. Both Level 6 losses were nci. Independent replay reproduced the ledger and report byte for byte.

The empty Level 6 case with reuse took 83.7 ns for Mech and 36.7 ns for C. Both were much slower than in 6b. The low alternating ratio uses that high empty median in its denominator. Level 12 alternating calls took 1.114 times the mean of the fixed cases. The full [raw transcript](../../results/m1-native10/raw.txt) includes the initial batches.
