# AArch64 unsigned bit-field selection on Apple M1

The Cranelift trial selects an unsigned bit-field extraction for a logical right shift followed by a contiguous low mask. It emits a single `ubfx` for eligible 32- and 64-bit values. The encoding check covered wrapped shifts, noncontiguous and redundant masks, a zero shift, and lowering with the change disabled. [Vendor patch](aarch64-bitfield-extract.patch.gz) · [Encoding check](replay/check-extract.rs) · [Results](field-encodings.txt)

The checked emitter produced both frozen encoder objects. Each diagnostic was linked through the same public C11 entry as the current package, and the link map verified the candidate entry. The comparison used the pinned libdeflate and the archive built at `173977fba4905357d7937a4b15a7f801ae96b985`. Every measured stream retained its expected output and inflated independently. These are paired measurements of checked diagnostic links. The standard two-level package has its own measurements and C11 validation. [Archive and baseline](../cost-cursors-and-bookkeeping) · [Build, object and driver identities](identities.json) · [Standard archive and direct comparison](package)

The first Level 12 attempt refused the changed cost solver with its original register profile. The retry matched the original IR block identities and successor lists before transferring register weights. It mapped 56 of 62 candidate block heads to the saved native layout and generated a complete layout for the new object. Match-finder settings and profiles came from the baseline. [Refusal](original-level12-profile-refusal.txt) · [Register mapping](phase-register-block-mapping.json) · [Layout mapping](phase-native-layout-mapping.json) · [Profiles](profiles)

## Paired comparison

The existing comparison alternates the diagnostic links and Mech/libdeflate order. Each case has one correctness warmup and two timed calls per link. X-ray has four timed calls. Counts use the per-case median. All sample files include warmups, sizes, hashes, elapsed time, thread CPU time and losses.

| Level | Suite | Archive wins | Candidate wins | Archive Mech / libdeflate ms | Candidate Mech / libdeflate ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | fixtures | 74/81 | 76/81 | 28.560 / 48.048 | 28.540 / 48.351 |
| 6 | Silesia | 12/12 | 12/12 | 1,446.307 / 1,877.862 | 1,460.242 / 1,889.701 |
| 12 | fixtures | 75/81 | 75/81 | 351.877 / 487.267 | 349.223 / 488.231 |
| 12 | Silesia | 11/12 | 12/12 | 28,191.517 / 33,703.715 | 28,380.704 / 33,888.895 |
| 12 | x-ray | 0/1 | 1/1 | 352.408 / 345.133 | 344.281 / 344.871 |

The Level 12 code change reduced the x-ray median by 8.128 ms compared with the archive. The candidate beat libdeflate in three of four timed pairs, with a median margin of 0.590 ms (0.17%). It produced the same 5,747,146-byte stream. The candidate's remaining fixture losses include `random-256`, `reymont-prefix-1024`, and `prefix-natural-1024`. [Level 6 samples](level6.json.gz) · [Level 12 fixtures and x-ray samples](level12-fixtures-and-xray.json.gz) · [Other Level 12 Silesia samples](level12-other-silesia.json.gz)

The previous Level 12 workers entered a prepared native encoder. The checked public path also admits the loans, evaluates work and accounts for the heap. The current and historical x-ray streams match. Earlier comparisons located changes in the generated cost solver and its caller. With bit-field selection, the new Level 12 object contains 111 `ubfx` instructions, including 82 in the checked root and one in the cost solver. [Historical comparison](../historical-transfer) · [Level 6 instruction counts](level6-encodings.json) · [Level 12 instruction counts](level12-encodings.json)

## Replay

Apply the vendor patch to the recorded compiler revision. Build the existing standard CLI with `--no-default-features --features full_compiler,cranelift_build`. Use the final Level 12 configuration and the Level 6 configuration from this directory. Make the saved profiles available alongside the existing library profiles. The intermediate configurations and scripts record the register and layout remapping.

Link the emitted object ahead of the published archive using the paired public driver. Confirm that the link map binds the tested entry to the emitted object. Run the existing comparison with the reference inputs, and select `fixtures silesia` for Level 6. The Level 12 runs select `fixtures x-ray` and the other eleven Silesia names separately, using the same driver binaries. The focused emitter was used for these checks after the full CLI build was interrupted under disk pressure. [Configurations](configs) · [Remapping and check scripts](replay) · [Public comparison runner](../outlined-reads-and-short-calls/compare.py) · [Timing driver](../outlined-reads-and-short-calls/paired-driver.c)
