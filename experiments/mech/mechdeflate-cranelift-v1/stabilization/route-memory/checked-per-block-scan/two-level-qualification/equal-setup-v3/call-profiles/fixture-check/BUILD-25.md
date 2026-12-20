# Test a loop exit layout and immutable reads

Measure the [same 81 fixtures per level](PLAN.md) once per pinned build, in the order below. Use both policies with the unchanged v3 consumer, 12 rotating rounds, and both changing-length controls. Each trial uses [the tuned 17 inputs](check17/inputs.sha256) plus the indicated configuration patch. Run sequentially on the M1 after all compiles and checks exit. Replay from a new folder. Compare every wall and process CPU time and thread count against default and tuned 17. In addition to the published v3 verdict, record the paired median of signed differences, counting ties as passes for both sides. Report disagreements and the intersection. Do not promote on a fixture result alone.

| Pin | Change from tuned 17 | Question |
|---|---|---|
| [ranges](check25-ranges/pin.json) | Extra range and join proofs, identical objects | How much did costs move with unchanged code? |
| [unlaid](check25-unlaid/pin.json) | Omit just one Level 12 layout, keep register weights | How much does the original layout matter? |
| [exit](check25-exit/pin.json) | Replace that layout with a loop that falls through on exit | Does removing a branch close the gap on the two names for the same 1 KiB text? |
| [lookup](check25-lookup/pin.json) | Enable Level 6 immutable defaulted reads, shifted extensions and prefetch base reuse | Does the combined setting help the 1 KiB text or affect the other fixtures? |

Use ranges as the contemporaneous reference. Check the unchanged level in each trial as a control. The lookup build bundles three settings, so any change there cannot be attributed to one setting alone. Report all results even when the unchanged level moves more than the changed level.

## Reproduce the layout

[Samples](../text-samples/m1/symbols.csv) put 8,277 of 24,000 Level 12 samples in the most sampled leaf with an existing layout. Remove its block order using the [unlaid patch](check25-unlaid/config.patch). The normal compiler emits the input object. On macOS with nm and objdump, run from this directory with MECH pointing at f8ee48d4e1 and OBJECT pointing at that program.o.

```sh
(cd layout25 && python3 -B -m unittest test_fallthrough.py)
python3 -B layout25/fallthrough.py "$OBJECT" mech_compact_numeric_3161_no_growth_composed \
  "$MECH/libraries/mechdeflate/profiles/3b898cc5b4a517f98c4bbc6369656705a53883fc2791e3144234fb2b6b2dc0a2.json" \
  new.json > moves.json
cmp moves.json layout25/moves.json
cmp new.json layout25/eb028fb17d896a7622b4b81fea5e31e22de0c40df7a163885675ebf053960444.json
```

[The tool](layout25/fallthrough.py) checks block boundaries, models direct control flow and one-hop jump threading, and moves a chain ending in a self-loop immediately before the exit when doing so reduces the number of extra jumps. It writes only a profile. The existing compiler checks and emits all instructions. The [proposal](layout25/moves.json) reduces the static count from 12 to 11. The [original latch](layout25/tuned.s) at 0x1750 branches on exit then jumps back. The [candidate](layout25/exit.s) branches back at 0x16bc and falls through on exit. All data operations in this loop are unchanged.

Copy new.json into libraries/mechdeflate/profiles under its new digest and apply the [exit patch](check25-exit/config.patch) to the original checkout. All other trials also start from the original checkout. Use the ordinary checked Cranelift build with the project limits and the patched .mcfg. The two Level 12 trials emit the single entry and verify its wrapper and header against the original single entry. The original single-entry object matches the two-entry program.o. The two Level 6 trials emit both entries and compare the other object, wrapper and header byte for byte. Each build stops after object emission at the packaging hook (status 65 in the [logs](layout25)). Link the checked object into the same two-entry [diagnostic host](../../history-workers/link_host.py) as check17 with 12 inline owner records. Each manifest records every input. Check the public consumer, differential cases, concurrency, shared context and lease before freezing.

## Untimed controls and refusals

The [range options](check25-ranges/config.patch) produced 982 unsigned proofs, 288 windows and 712 reads, leaving both objects unchanged. The [lookup options](check25-lookup/config.patch) changed the number of folded immutable reads from 2 to 15.

The [root select trial](layout25/root) folded 348 choices but the final verifier could no longer certify an indexed read. The [release trial](layout25/retire) shared setup across 2,024 calls in seven stubs but failed to establish a unique non-null guard. Keep both verification failures and exclude both from timing. No compiler code, runtime code, test limits or Mech programs change in these trials.

A separate [diagnostic rebuild](layout25/diagnostic) enables existing log lines in the failed read proof. It retained the address check but lost the current initialized-length witness at source operation 72110. The trace patch only enabled messages. This compiler did not build any timed artifact.
