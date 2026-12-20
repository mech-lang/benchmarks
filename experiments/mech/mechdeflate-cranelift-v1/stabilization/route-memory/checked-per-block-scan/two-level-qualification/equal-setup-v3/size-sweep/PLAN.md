# Mid-size route checks and samples

Apply the unchanged Level 6 source predicates to all 120 exact mid-file segments specified by the qualification 04 ledger. Refuse an unresolved branch. Compare with the historical B ratios and retain the input identities. The branch analysis is independent of native code generation. The 65,536-byte inputs reach neither worker threshold.

Collect 12,000 main-thread samples per codec per file for mr and x-ray, Level 6, both contexts reused. Use the same pinned [sampling binary, sources, archive and compiler](../call-profiles/baseline.json) as the small-call study. Require successful inflation and equal output before and after sampling. Keep raw observations and symbol totals. Never include these diagnostic runs in a timing verdict.

For a later serial comparison, set the history worker count to zero and omit striped index preparation in the generated .mcfg. Check worker starts with the v3 consumer. Freeze each archive and binary before timed runs.

The commands take the library source directory, original qualification 04 ledger and directory of Silesia files.
```sh
python3 -B routes.py "$LIBRARY" "$LEDGER" "$CORPUS" routes.csv
python3 -B profile_routes.py "$SAMPLER" "$LEDGER" "$CORPUS" m1-samples-b
```

## Sampling stop condition

The first run stopped at the count check on mr. The signal handler collected 12,005 samples, and the caller checks its target only between whole calls. The first raw file and incomplete output remain in m1-samples. In the second run, require at least 12,000 observations, the sampler capacity as an upper bound, and an exact match between each recorded count and the number of raw addresses. Retain all observations in a new folder. The sampling binary and inputs are unchanged.
