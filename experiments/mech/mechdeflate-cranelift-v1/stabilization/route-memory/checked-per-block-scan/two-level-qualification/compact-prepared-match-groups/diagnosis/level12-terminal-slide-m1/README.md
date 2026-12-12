# Level 12 terminal match-table rebase

The slide-fence build won nine of the twelve targeted fixtures in both orders.
The published archive won eight on the same schedule. The candidate separately
won each of the three Silesia controls, matching the frozen output streams
and independently inflating. It retained both published phase weight and
layout profiles. A standard two-level archive build is underway.
[Fixture summary](slide-fence-summary.json) · [Fixture pins](slide-fence-pins.json) ·
[Silesia observations](slide-fence-controls.json.gz) · [Resource report](slide-fence-resources.json.gz)

| Level 12 fixture | Library forward | Candidate forward | Library reverse | Candidate reverse |
| --- | ---: | ---: | ---: | ---: |
| random-32769 | 0.9898× | 0.9271× | 0.9696× | 0.9129× |
| prefix-random-32769 | 0.9705× | 0.9182× | 0.9786× | 0.9121× |
| heldout-random-65537 | 1.0152× | 0.9707× | 1.0085× | 0.9779× |

Times are ratios to pinned libdeflate. The full timing files preserve
every trial, actor order, correctness check and absolute time.
[Forward](slide-fence-forward.jsonl.gz) · [Reverse](slide-fence-reverse.jsonl.gz)

Extending the existing pricing-model stability check to every nonempty block
matched the frozen streams. Its eight-fixture screen retained five wins
in both orders for both archives. The two 1 KiB inputs still trailed.
[Short-model screen](short-model-summary.json)

Samples of the published archive's 32,769-byte random fixture recorded 16 of
705 invocation samples in a table copy under the writable-backing call. The
following generated loop rebases the 512 KiB halfword array. That final slide
leaves one byte. The match finder requires at least five available bytes.

Moving the table map inside its match-search arm removed the terminal rebase.
The physical verifier encountered the current ordinal on an unsigned
inclusive check against 258 for a 259-element row. The proof binds the same
selected base and ordinal and requires the inclusive limit to be strictly
below the initialized extent. The selected comparison comes from a widened
integer comparison tested against one.
[Source change](skip-in-terminal-window.patch.gz) ·
[Read proof](inclusive-index-proof.patch.gz) · [Resource report](selected-resources.json.gz)

The checked C11 diagnostic passed its work, backing, denial, retry and
concurrency checks. It matched the frozen streams and passed independent
inflation on the twelve-fixture screen. Both directions measured three
diagnostic wins. The published archive measured seven wins in both directions
on those inputs. The transferred register profile retained 756 of 1,074
matcher weights and both existing cost profiles.
[Raw comparison](focused-screen-summary.json) ·
[Weighted comparison](weighted-screen-summary.json)

The matched unweighted comparison kept all other timing conditions the
same. At 32,768 bytes of random input, moving the rebase took 10.8–11.0%
more time. At 32,769 bytes it took 3.1–4.0% more time with the last rebase
eliminated. The source transformation is still slower than the published
matcher. [Matched control](unweighted-against-control-summary.json)

The next source variant preserves the window stride and makes the terminal
fence equal to input length when another slide would leave fewer than five
bytes. Its source patch includes the matching whole-entry schedule proof.
[Slide fence patch](terminal-slide-fence.patch.gz)
