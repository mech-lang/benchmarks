# Which loops consume time on the 128-byte and text losses?

The two scalar reductions accounted for 2,456 of 12,000 main-thread samples (20.47%) on 128-biased-dynamic and 1,464 (12.20%) on prefix-periodic-1024. The simpler loop is a read-only U32 by U8 dot product. The other one also adds the high bits of another U32 to each byte weight before multiplying. Both check the accumulator on every step. [Instruction ranges](attribute.py) include the separate back edges. These addresses were read from the linked sampling binary with otool and apply only to that binary.

| Level | Fixture | Most sampled function | Samples / 12,000 | Share |
|---|---|---|---:|---:|
| 6 | 128-biased-dynamic | checked entry | 8,025 | 66.9% |
| 6 | prefix-periodic-1024 | checked entry | 8,120 | 67.7% |
| 6 | reymont-prefix-1024 | checked entry | 5,883 | 49.0% |
| 6 | prefix-natural-4096 | numeric_56724_vector | 4,145 | 34.5% |
| 6 | prefix-natural-8192 | numeric_56724_vector | 6,573 | 54.8% |
| 12 | prefix-natural-1024 | numeric_3161_no_growth_composed | 4,041 | 33.7% |
| 12 | reymont-prefix-1024 | numeric_3161_no_growth_composed | 4,120 | 34.3% |

The simple loop accounted for 1,525 and 675 samples on the first two inputs. The shifted loop took 931 and 789. This motivates checking whether the existing unsigned widening reduction applies when enabled through the Level 6 configuration. Neither loop explains the text losses. For example, on Level 6 the 4,096-byte natural case spent 1,281 samples in zeroing memory and the 8,192-byte case spent 612 there. The call site of the shared zeroing routine remains unconfirmed.

All seven observations used [the frozen M1 sampler](pin.json) and the same archive as [the tuned full run](../../native12.json). Both output checks matched on all inputs. The sampler ran concurrently with a Rust test build. It captured program counters in the main thread via signals, so scheduling, interrupts and attribution to the following instruction can bias the counts. The [84,000 raw samples and symbol counts](m1/) are diagnostic. No timer or speed claim is based on this run. The [full paired times and CPU measurements](../../results/m1-native12/ledger.csv) came from a separate execution.
