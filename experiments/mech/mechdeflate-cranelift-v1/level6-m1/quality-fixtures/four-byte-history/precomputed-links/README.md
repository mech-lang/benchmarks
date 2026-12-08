# Precomputed predecessor links

This trial built a separate distance table before performing lazy match
selection. It generated five overlapping four-byte keys from each
eight-byte input word and inserted the keys in source order.

All 81 streams reproduced the incumbent output. On the 1 MiB natural
fixture the precomputed variant took 2.154× libdeflate's time. The
four-byte parser took 2.028× and the incumbent took 2.120× in the same
screen. The trial recovered zero wins over the eight timed inputs.

[Paired times](observations.json.gz) · [All stream hashes](verified.json.gz) · [Build identities](build-pins.json) · [Source](level6.mec.gz)
