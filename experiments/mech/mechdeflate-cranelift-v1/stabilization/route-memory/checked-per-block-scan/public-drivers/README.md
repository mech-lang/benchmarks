# Public MechDeflate benchmark drivers

Link the fixture and Silesia workers after freezing a relocated two-level archive.

```sh
bash link.sh /path/to/mechdeflate ARCHIVE_SHA256 /path/to/new-driver-directory
```

The link command verifies the archive before and after producing each executable. It saves both link maps and the archive and executable hashes.

The fixture worker takes a binding JSON file and the fixture case list under the existing persistent-worker protocol. Set the binding's `level` to 6 or 12. Each case needs its original input, prefix and capacity plus its frozen expected stream at that level. The worker checks the exact stream and independently inflates its raw suffix outside the timed invocation.

The Silesia worker takes a corpus file path and accepts the original `--verify` mode. Set `MECHDEFLATE_LEVEL=6` or `MECHDEFLATE_LEVEL=12` for the Mech actor. The worker preloads the input, then creates the context before signalling readiness. Use the existing Silesia campaign for independent inflation, warmups, paired order and aggregation.

The same link command builds `level6-actor` with the historical Level 6 numeric batch protocol and records the archive, actor and link map in `level6-binding.json`. Run the original 21-session `confirm.py` with `--public-binding /path/to/level6-binding.json`. Use `--smoke` with that binding to verify and inflate the first prefixed fixture and Silesia `xml` and exercise a paired batch on each. The full run verifies all 93 frozen Mech and libdeflate stream digests before timing.
