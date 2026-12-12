# Combined bounds and selector check

The scalar append combines the original literal bound and selector into one branch. Deferring the selector is admissible when all intervening instructions are pure. The native block map retains all 289 register frequencies.

The build won 8/9 fixtures in forward order and 9/9 in reverse. The forward distribution-change ratio was 1.002671×. On four Silesia files, the build won sao and xml and lost mr and x-ray. All four streams matched the frozen outputs and independently inflated.
[Fixture summary](fixture-summary.json) · [Forward](forward.jsonl.gz) · [Reverse](reverse.jsonl.gz) · [Silesia results](silesia.json)

The paired and static fused builds were also sampled at the same link positions on mr and x-ray. These samples record instructions and call stacks. The performance counts come from the timed comparisons above.
[Profile inputs](profiling-inputs.json) · [Fused mr profile](mr-fused.sample.gz) · [Paired mr profile](mr-paired.sample.gz)
