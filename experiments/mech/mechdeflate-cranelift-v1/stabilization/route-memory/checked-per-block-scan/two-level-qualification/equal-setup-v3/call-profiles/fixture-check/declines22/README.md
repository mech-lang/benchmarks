# Both byte-write configurations failed before timing

Use the [checked compiler](compiler21.sha256) from 0eb5c744e8 and the unchanged two-entry build with each Level 6 config patch independently. Both failed admission. Neither produced a library or timing.

* [Packed ends](ends.patch) changed the verified byte stores at source site 6843. The compiler rejected the selected implementation in [the emission log](ends.log.gz).
* [Shared growth and direct runtime calls](capacity+direct.patch) left a writable row unaccounted for in [the emission log](capacity+direct.log.gz). This combined trial does not identify which change was responsible.

The [input hashes](inputs.sha256) cover each config and the uncompressed log. No production checks were disabled. The [profile](../../text-samples/README.md) puts the byte stores themselves at roughly one percent of main-thread samples on a 1 KiB text prefix.
