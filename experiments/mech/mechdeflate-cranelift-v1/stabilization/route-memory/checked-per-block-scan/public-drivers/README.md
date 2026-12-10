# Public MechDeflate benchmark drivers

Link the fixture and Silesia workers after freezing a relocated two-level archive.

```sh
bash link.sh /path/to/mechdeflate ARCHIVE_SHA256 /path/to/new-driver-directory
```

The link command verifies the archive before and after producing each executable. It saves both link maps and the archive and executable hashes.

The fixture worker takes a binding JSON file and the fixture case list under the existing persistent-worker protocol. Set the binding's `level` to 6 or 12. Each case needs its original input, prefix and capacity plus its frozen expected stream at that level. The worker checks the exact stream and independently inflates its raw suffix outside the timed invocation.

The Silesia worker takes a corpus file path and accepts the original `--verify` mode. Set `MECHDEFLATE_LEVEL=6` or `MECHDEFLATE_LEVEL=12` for the Mech actor. The worker preloads the input, then creates the context before signalling readiness. Use the existing Silesia campaign for independent inflation, warmups, paired order and aggregation.

Public timing workers request the full per-invocation work allowance so that the checked encoder can reach every frozen corpus case. The production C11 consumer independently tests finite work and backing refusal.

The same link command builds `level6-actor` with the historical Level 6 numeric batch protocol and records the archive, actor and link map in `level6-binding.json`. Run the original 21-session `confirm.py` with `--public-binding /path/to/level6-binding.json`. Use `--smoke` with that binding to verify and inflate the first prefixed fixture and Silesia `xml` and exercise a paired batch on each. The full run verifies all 93 frozen Mech and libdeflate stream digests before timing.

## Archive-bound Level 12 campaign

`link.sh` writes `level12-binding.json` with the explicit level, public entry symbol, archive digest and both worker and link map digests.

Prepare the fixed fixtures using `experiments/mech/mechdeflate-81-v1/replay_timings.py --prepare-only`. Use the verified historical F direct campaign as the reference. Its directory contains the original `inputs.json` and `fixture-stage.json`. The collector verifies the historical worker identities and the three recorded sessions' schedule. It checks the separately staged fixture input, prefix and complete output before opening the workers. It verifies each Silesia suffix by exact digest and independent inflation.

```sh
python3 -B qualify-level12.py \
  --binding "$DRIVERS/level12-binding.json" \
  --fixture-stage "$FIXTURES" --prior-campaign "$F_DIRECT_CAMPAIGN" \
  --corpus "$SILESIA" --output "$FRESH_SMOKE" --smoke
```

The smoke uses the prefixed stored fixture and Silesia `xml`. Use a fresh output path and omit `--smoke` for the three-session campaign. The four historical fixture workers retain two complete permutation cycles per leg. Each Silesia leg retains one cycle of all six orders for F, the public archive and pinned libdeflate. Every fixture and Silesia result stays associated with its session, traversal order and slot mapping.

Preparation was verified on the M1 against a fresh 81-fixture stage and the 12 original Silesia input hashes. Both slot variants of the adapted controller were checked. Public archive execution remains pending production emission.
