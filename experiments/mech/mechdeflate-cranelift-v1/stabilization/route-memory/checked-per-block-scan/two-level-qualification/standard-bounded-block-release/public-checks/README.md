# Public checks and Level 6 source mismatch

The relocated archive passed the [production C11 consumer](production-consumer.stdout). Both public bindings and all four link maps identify the same static library. With 200,003 input bytes, the measured work thresholds were 41,795,968,751,718 for Level 6 and 1,560,476,018,198,444 for Level 12. Backing thresholds were 732,604 and 9,122,804 bytes. Work and backing refusal, live-result preservation, retry, cleanup, interleaved levels and independent raw inflation passed.

The [Level 12 smoke](level12-smoke.json) passed on the prefixed stored fixture and XML. The initial helper-location check failed before measurement because the current checkout had newer helper files. The successful run used the original F campaign directory and verified all recorded helper hashes. The initial preflight logs are in [attempts](attempts/).

Level 6 failed its [frozen XML digest](level6-public-smoke.stderr). The suffix inflated correctly but used 999,651 bytes instead of 684,405. An untimed replay checked all 93 inputs, prefixes and streams against the old parser, the final serial parent, the final parallel worker and pinned libdeflate.

| Suite | Correct inflation | Matches earlier parser | Matches required worker | Archive bytes | Required bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixtures | 81/81 | 81/81 | 29/81 | 2,734,190 | 2,555,263 | 2,555,922 |
| Silesia | 12/12 | 12/12 | 0/12 | 79,398,819 | 67,509,984 | 67,509,984 |

The source fragment, assembler, shared source and configuration match the earlier fixture-parity pins. The [archive and parallel worker records](level6-streams.json) and [serial parent checks](level6-serial-parent.json) bind the mismatch to the encoder revision. Both later workers matched all 93 required streams exactly. The public benchmark gates remain open. The next package must use the winning implementation and repeat public qualification.

The original build and helper hashes, both executable bindings, [public workers and maps](public-drivers.tar.gz), [C11 executable](production-consumer.gz), [C11 link map](production-consumer.map.gz), [Level 12 raw smoke](level12-smoke.tar.gz) and Level 6 failure are preserved. The linker assumed macOS for both generated Mach-O program objects.
