# Smaller match cache for short Level 12 inputs

A position with `r` input bytes remaining can contribute one header and at most one match for each distinct length from 3 through `r`. A skipped position needs one header. Summing over the input gives at most `1 + N*(N-1)/2` records. The cache also retains the previous linear and fixed bounds. The checked scan proof covers the same row, proved match lengths, skipped records, rewinds and carried groups. The selected contract charges the shorter allocation. [Capacity arithmetic](diagnostics/cache-capacity.json) · [C11 backing checks](package/checks/backing-comparison.json)

The Level 12 source change shifted the profile coordinates. Both saved register streams differ only in relocated error origins. Their branch structure, weights and block layout were recovered before timing. The unweighted and weighted tests each retain their complete fixture results. [Origin differences](diagnostics/source-origin-changes.json) · [Unweighted comparison](diagnostics/level12-unweighted.json.gz) · [Weighted comparison](diagnostics/level12-weighted.json.gz) · [Checked compile](diagnostics/rebound-profile-compile.txt)

The separate Level 6 distance-price trial lost one fixture overall in this comparison and retained 12/12 on Silesia. The current archive uses the earlier Level 6 object. The checked-arithmetic and select settings emitted the same object as the distance-price trial. [Level 6 comparison](diagnostics/level6-distance-price.json.gz) · [Compiler receipt](diagnostics/level6-predicate-folds.txt)

Checking for identical refinement costs at shorter lengths left both 1 KiB natural prefixes slower than libdeflate. [All refinement trial observations](diagnostics/level12-stable-rebound.json.gz)

[Rebuilt archive, checks and full timing rows](package)
