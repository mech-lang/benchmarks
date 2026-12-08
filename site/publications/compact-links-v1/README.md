# Compact benchmark links

The explorer automatically chooses the shortest supported link representation.
Small views use short field identifiers; larger views use LZ-String compression.
Saved language tabs and Data row selections remain structured during compression,
avoiding repeated URL escaping. The Copy short link button and the address bar
share the same canonical state.

Links include benchmark and language selections, facets, years, source measures,
display layers, axes, language comparisons, source inspectors, table sorts and
Data selections. Existing version-1 links remain readable. Version-2 field and
enum identifiers are permanent and do not use mutable catalog positions.
Malformed records and oversized decompressed data are rejected before applying
the existing catalog validation. The LZ-String 1.5.0 compression core is vendored
with its license and provenance in `site/src/link_compression.mjs`.

Links carry their own state and need no saved-state service. Their length grows
with the amount of selected data. Thirteen archived links preserve every
parameter in the codec checks. The browser regression covers twelve view
scenarios plus clipboard, history, legacy and malformed-link checks. The Data
regression restores all 3,361 selected observations in a fresh browser and checks
the exact implementation identity in exported links. No timing observations or
benchmark source programs change.

The website publication updates only the sharing modules, copy-button label and
asset versions. The current published data, theme, metrics, PolyBench media and
other website assets are retained. `preparation.json` binds the exact files;
`validation.json`, `local-view-links.json`, `local-data.json` and `unit-links.json`
retain the checks and measured link lengths.
