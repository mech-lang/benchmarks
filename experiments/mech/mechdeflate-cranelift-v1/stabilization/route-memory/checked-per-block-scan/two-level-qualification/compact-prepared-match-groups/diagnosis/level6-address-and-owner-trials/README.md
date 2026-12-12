# Combining the checked Level 6 changes

This trial enables the [fresh owner-count folds](../level6-fresh-owner-counts) on the [distance price source and proof](../branch-bit-field-reuse/level6-distance-price.patch.gz). Fixture wins went from 74/81 to 73/81 in their paired comparison. Both actors won 12/12 Silesia files and passed the frozen stream and independent inflate checks. [All timing rows](owner-and-price.json.gz) · [C11 consumer](owner-and-price-consumer.txt) · [Identities](owner-and-price-identities.json)

Mech's median fell from 31.875 to 25.854 µs under the Reymont 1 KiB label and from 41.688 to 37.208 µs on the natural 4 KiB fixture. Under the natural 1 KiB label it rose from 26.771 to 27.521 µs. The current release uses the previous Level 6 object. [Published archive](../short-input-cache/package)

## Scaled dictionary addresses

The Cranelift rule folds a multiply by the memory access width into an AArch64 indexed address. The compiler built the candidate through checked Level 6 admission. There were 172 scaled halfword loads in the published Level 6 object and 270 in the candidate. Fixture wins went from 73/81 to 75/81 and Silesia wins went from 12/12 to 12/12. [Patch](scaled-addresses.patch.gz) · [Instruction counts](instruction-counts.json) · [All observations](scaled-addresses.json.gz) · [C11 consumer](scaled-addresses-consumer.txt)

## Scaled addresses with owner-count folds

Both compiler changes were applied to the same frozen Level 6 source. Fixture wins went from 72/81 to 75/81 and Silesia wins went from 12/12 to 12/12. The trial kept every timing and passed the C11 consumer and stream checks. [Configuration](scaled-and-owners.mcfg) · [All observations](scaled-and-owners.json.gz) · [Identities](scaled-and-owners-identity.json)
