# Supplemental v6 proof checks on Apple M1

Tested commit `9765629edbba0b0e8b6c434d66c70c7459e9c004` changes only the three test files. The native implementation and previously linked objects remain those of `f3ab0ccbb402597633208416d750ac2639397c92`. [Full M1 validation](../../f3ab0ccbb402597633208416d750ac2639397c92/compact-collection-composition/validation.md)

The corrected invocation selection passed 21 tests. It uses an unsupported atom tag in the malformed record and exercises overflow in visit sums, builder byte lengths, copy counts and the final work charge. [Invocation check](checks/invocation.log)

The selected-code test exercises exact, wrong-width, nonconsuming and dynamic helper layouts under the same builder provenance. The source-refusal check covers an ambiguous join between two finished rows in both artifact forms. [Selected-code check](checks/builder-context.log) · [Source refusals](checks/composition-refusals.log)
